import frappe
from .courier_adapter import get_courier_adapter

@frappe.whitelist()
def create_courier_shipment(delivery_order_name):
	"""Create shipment with assigned courier partner"""
	
	delivery_order = frappe.get_doc("Delivery Order", delivery_order_name)
	
	if delivery_order.delivery_type != "3rd Party Courier":
		frappe.throw("Delivery type must be 3rd Party Courier")
	
	if not delivery_order.preferred_courier:
		frappe.throw("Please select a courier partner")
	
	if delivery_order.tracking_number:
		frappe.throw("Shipment already created")
	
	try:
		# Get courier adapter and create shipment
		adapter = get_courier_adapter(delivery_order.preferred_courier)
		result = adapter.create_shipment(delivery_order)
		
		# Update delivery order with tracking number
		delivery_order.tracking_number = result["tracking_number"]
		delivery_order.status = "Ready"
		delivery_order.save()
		
		# Create initial tracking event
		frappe.get_doc({
			"doctype": "Shipment Tracking",
			"delivery_order": delivery_order_name,
			"event_type": "Ready",
			"event_note": f"Shipment created with {delivery_order.preferred_courier}"
		}).insert()
		
		frappe.msgprint(f"Shipment created successfully. Tracking: {result['tracking_number']}")
		
		return {
			"success": True,
			"tracking_number": result["tracking_number"]
		}
		
	except Exception as e:
		frappe.log_error(f"Shipment creation failed: {str(e)}", "Courier Integration")
		frappe.throw(f"Failed to create shipment: {str(e)}")

@frappe.whitelist()
def sync_shipment_status(delivery_order_name):
	"""Manually sync shipment status from courier"""
	
	delivery_order = frappe.get_doc("Delivery Order", delivery_order_name)
	
	if not delivery_order.tracking_number or not delivery_order.preferred_courier:
		frappe.throw("No tracking number or courier partner found")
	
	try:
		adapter = get_courier_adapter(delivery_order.preferred_courier)
		status_data = adapter.get_shipment_status(delivery_order.tracking_number)
		
		if status_data:
			# Update status based on courier response
			from fleet_management.fleet_management.tasks import update_delivery_status
			update_delivery_status(delivery_order_name, status_data)
			frappe.msgprint("Status updated successfully")
		else:
			frappe.msgprint("No status update available")
			
	except Exception as e:
		frappe.log_error(f"Status sync failed: {str(e)}", "Courier Integration")
		frappe.throw(f"Failed to sync status: {str(e)}")