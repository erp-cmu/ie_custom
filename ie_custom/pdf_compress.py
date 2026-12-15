"""Site-wide nightly compression of PDF attachments with Ghostscript.

Goes through Frappe's File records (not the folders on disk, so File sizes and hashes stay right), one
physical file at a time (several File records may share one file). A file is processed once: the PDF
Compression Log keeps its content hash, and only a changed file is tried again.

Rules: signed or encrypted PDFs are skipped (rewriting would break a signature); the result replaces the
original only when Ghostscript succeeds within the time limit, the output is smaller and has the same
number of pages. Each night stops after a time budget, so a backlog is worked through over several nights.
"""

import os
import subprocess
import time

import frappe
from frappe.core.doctype.file.utils import get_content_hash

LOG = "PDF Compression Log"
TIME_LIMIT = 300  # seconds per file
NIGHT_BUDGET = 60 * 60  # seconds per run
GS = [
	"gs",
	"-sDEVICE=pdfwrite",
	"-dCompatibilityLevel=1.4",
	"-dPDFSETTINGS=/ebook",
	"-dNOPAUSE",
	"-dQUIET",
	"-dBATCH",
]


def run(budget: int = NIGHT_BUDGET, limit: int | None = None) -> dict:
	"""Process unprocessed PDFs until the time budget (seconds) or `limit` files are used up."""
	start, counts = time.monotonic(), {}
	for n, url in enumerate(_pending()):
		if (limit is not None and n >= limit) or time.monotonic() - start > budget:
			break
		try:
			status = compress(url)
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title=f"PDF compression: {url}")
			_log(url, "Failed", note="Unexpected error; see Error Log")
			status = "Failed"
		frappe.db.commit()
		counts[status] = counts.get(status, 0) + 1
	return counts


def _pending():
	"""file_url of PDFs whose current content has no log yet."""
	rows = frappe.db.sql(
		"""
		select f.file_url, max(f.content_hash) as content_hash
		from `tabFile` f
		where f.is_folder = 0 and f.file_url like '%%.pdf'
			and (f.file_url like '/files/%%' or f.file_url like '/private/files/%%')
		group by f.file_url
		order by min(f.creation)
		""",
		as_dict=True,
	)
	done = {
		(r.file_url, r.content_hash)
		for r in frappe.get_all(LOG, fields=["file_url", "content_hash"], limit_page_length=0)
	}
	for r in rows:
		if (r.file_url, r.content_hash) not in done:
			yield r.file_url


def _path(url: str) -> str:
	private = url.startswith("/private/")
	return os.path.abspath(
		frappe.get_site_path("private" if private else "public", "files", url.rsplit("/", 1)[-1])
	)


def _pages(path: str) -> int | None:
	from pypdf import PdfReader

	try:
		reader = PdfReader(path)
		if reader.is_encrypted:
			return None
		return len(reader.pages)
	except Exception:
		return None


def _is_signed(path: str) -> bool:
	# every PDF signature dictionary has a /ByteRange entry
	with open(path, "rb") as fh:
		return b"/ByteRange" in fh.read()


def _is_encrypted(path: str) -> bool:
	from pypdf import PdfReader

	try:
		return PdfReader(path).is_encrypted
	except Exception:
		return False


def compress(url: str) -> str:
	path = _path(url)
	if not os.path.exists(path):
		return _log(url, "Failed", note="File not found on disk")
	with open(path, "rb") as fh:
		original_hash = get_content_hash(fh.read())
	original = os.path.getsize(path)
	common = {"original_size": original, "original_hash": original_hash}
	if _is_signed(path):
		return _log(url, "Skipped", note="Digitally signed", content_hash=original_hash, **common)
	if _is_encrypted(path):
		return _log(url, "Skipped", note="Encrypted", content_hash=original_hash, **common)
	pages = _pages(path)
	if not pages:
		return _log(url, "Skipped", note="Cannot be read as a PDF", content_hash=original_hash, **common)
	common["pages"] = pages

	# a short name: the original name plus a suffix can pass the 255-byte limit (Thai is 3 bytes a letter)
	tmp = os.path.join(os.path.dirname(path), f".pdf-compress-{frappe.generate_hash(length=10)}.tmp")
	try:
		proc = subprocess.run(
			[*GS, f"-sOutputFile={tmp}", path], capture_output=True, timeout=TIME_LIMIT, check=False
		)
	except subprocess.TimeoutExpired:
		_remove(tmp)
		return _log(
			url,
			"Failed",
			note=f"Ghostscript took longer than {TIME_LIMIT} s",
			content_hash=original_hash,
			**common,
		)
	if proc.returncode != 0 or not os.path.exists(tmp):
		_remove(tmp)
		note = (proc.stderr or b"").decode(errors="replace")[-500:] or "Ghostscript failed"
		return _log(url, "Failed", note=note, content_hash=original_hash, **common)

	new = os.path.getsize(tmp)
	if new >= original:
		_remove(tmp)
		return _log(url, "Not Smaller", new_size=new, content_hash=original_hash, **common)
	if _pages(tmp) != pages:
		_remove(tmp)
		return _log(
			url,
			"Failed",
			note="Page count changed; original kept",
			new_size=new,
			content_hash=original_hash,
			**common,
		)

	os.replace(tmp, path)
	with open(path, "rb") as fh:
		new_hash = get_content_hash(fh.read())
	# every File record that points at this file
	frappe.db.set_value(
		"File", {"file_url": url}, {"file_size": new, "content_hash": new_hash}, update_modified=False
	)
	return _log(
		url,
		"Compressed",
		new_size=new,
		saved_percent=round(100 * (original - new) / original, 1),
		content_hash=new_hash,
		**common,
	)


def _log(url: str, status: str, **values) -> str:
	frappe.get_doc({"doctype": LOG, "file_url": url, "status": status, **values}).insert(
		ignore_permissions=True
	)
	return status


def _remove(path: str) -> None:
	if os.path.exists(path):
		os.remove(path)
