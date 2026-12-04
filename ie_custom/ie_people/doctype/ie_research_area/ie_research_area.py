# Copyright (c) 2026, IE and contributors
# For license information, please see license.txt

import re

from frappe.model.document import Document


class IEResearchArea(Document):
	def validate(self):
		self.area_name = (self.area_name or "").strip()
		# same shape as the WordPress slugs: "AI/Machine Learning" -> "ai-machine-learning"
		self.slug = re.sub(r"[^a-z0-9]+", "-", self.area_name.lower()).strip("-")
