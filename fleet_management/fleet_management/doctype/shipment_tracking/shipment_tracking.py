import frappe
from frappe.model.document import Document

class ShipmentTracking(Document):
	def after_insert(self):
		self.update_delivery_order_status()
		self.send_customer_notification()
	
	def update_delivery_order_status(self):
		"""Update delivery order status based on tracking event"""
		delivery_order = frappe.get_doc("Delivery Order", self.delivery_order)
		
		status_mapping = {
			"Picked": "Picked",
			"In Transit": "In Transit", 
			"Out for Delivery": "Out for Delivery",
			"Delivered": "Delivered",
			"Failed": "Failed",
			"Returned": "Returned"
		}
		
		if self.event_type in status_mapping:
			delivery_order.status = status_mapping[self.event_type]
			if self.event_type == "Delivered":
				delivery_order.actual_delivery_date = frappe.utils.today()
			delivery_order.save()
	
	def send_customer_notification(self):
		"""Send SMS/WhatsApp notification to customer"""
		delivery_order = frappe.get_doc("Delivery Order", self.delivery_order)
		
		templates = {
			"Picked": "Your order {order_no} has been picked up and is on the way.",
			"Out for Delivery": "Your order {order_no} is out for delivery today.",
			"Delivered": "Your order {order_no} has been delivered successfully. Thank you!",
			"Failed": "Delivery attempt failed for order {order_no}. We will try again."
		}
		
		if self.event_type in templates and delivery_order.contact_mobile:
			message = templates[self.event_type].format(order_no=delivery_order.name)
			# Queue SMS/WhatsApp notification
			frappe.enqueue("fleet_management.utils.send_sms", 
				phone=delivery_order.contact_mobile,
				message=message,
				queue="short"
			)