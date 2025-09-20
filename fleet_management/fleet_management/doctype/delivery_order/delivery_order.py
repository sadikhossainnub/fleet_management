import frappe
from frappe.model.document import Document

class DeliveryOrder(Document):
	def validate(self):
		self.validate_mobile_number()
		self.calculate_total_weight()
	
	def validate_mobile_number(self):
		if self.contact_mobile:
			mobile = self.contact_mobile.strip()
			if not (mobile.startswith('+880') or mobile.startswith('01')):
				frappe.throw("Mobile number must start with +880 or 01")
	
	def calculate_total_weight(self):
		total = 0
		for item in self.items:
			if item.weight:
				total += item.weight
		self.total_weight = total
	
	def on_update(self):
		if self.status == "Delivered" and self.cod_amount and self.payment_method == "COD":
			self.create_payment_entry()
	
	def create_payment_entry(self):
		# Create payment entry for COD collection
		if not frappe.db.exists("Payment Entry", {"reference_name": self.name}):
			payment_entry = frappe.get_doc({
				"doctype": "Payment Entry",
				"payment_type": "Receive",
				"party_type": "Customer",
				"party": self.customer,
				"paid_amount": self.cod_amount,
				"received_amount": self.cod_amount,
				"reference_name": self.name,
				"reference_doctype": "Delivery Order"
			})
			payment_entry.insert()