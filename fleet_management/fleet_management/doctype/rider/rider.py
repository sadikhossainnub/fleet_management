import frappe
from frappe.model.document import Document

class Rider(Document):
	def validate(self):
		self.validate_phone_number()
	
	def validate_phone_number(self):
		if self.phone:
			phone = self.phone.strip()
			if not (phone.startswith('+880') or phone.startswith('01')):
				frappe.throw("Phone number must start with +880 or 01")
	
	def get_assigned_deliveries(self, date=None):
		"""Get deliveries assigned to this rider"""
		if not date:
			date = frappe.utils.today()
		
		return frappe.get_all("Delivery Order",
			filters={
				"assigned_rider_or_courier": self.name,
				"expected_delivery_date": date,
				"status": ["in", ["Ready", "Picked", "In Transit", "Out for Delivery"]]
			},
			fields=["name", "customer", "delivery_address", "contact_mobile", "status", "cod_amount"]
		)