import frappe
from fleet_management.fleet_management.utils.courier_adapter import get_courier_adapter

def sync_courier_status():
	"""Sync status from courier partners"""
	
	# Get all delivery orders with external tracking
	orders = frappe.get_all("Delivery Order", 
		filters={
			"delivery_type": "3rd Party Courier",
			"tracking_number": ["!=", ""],
			"status": ["not in", ["Delivered", "Returned", "Failed"]]
		},
		fields=["name", "tracking_number", "preferred_courier"]
	)
	
	for order in orders:
		try:
			if order.preferred_courier:
				adapter = get_courier_adapter(order.preferred_courier)
				status_data = adapter.get_shipment_status(order.tracking_number)
				
				if status_data:
					# Update delivery order status based on courier response
					update_delivery_status(order.name, status_data)
					
		except Exception as e:
			frappe.log_error(f"Status sync failed for {order.name}: {str(e)}", "Courier Sync")

def update_delivery_status(delivery_order_name, status_data):
	"""Update delivery order status from courier data"""
	
	# Map courier status to internal status
	status_mapping = {
		"picked_up": "Picked",
		"in_transit": "In Transit",
		"out_for_delivery": "Out for Delivery", 
		"delivered": "Delivered",
		"failed": "Failed",
		"returned": "Returned"
	}
	
	courier_status = status_data.get("status", "").lower()
	internal_status = status_mapping.get(courier_status)
	
	if internal_status:
		# Create tracking event
		frappe.get_doc({
			"doctype": "Shipment Tracking",
			"delivery_order": delivery_order_name,
			"event_type": internal_status,
			"event_note": f"Status updated from courier: {courier_status}"
		}).insert()

def cleanup_old_tracking():
	"""Clean up old tracking records"""
	
	# Delete tracking records older than 90 days
	frappe.db.sql("""
		DELETE FROM `tabShipment Tracking`
		WHERE creation < DATE_SUB(NOW(), INTERVAL 90 DAY)
	""")
	
	frappe.db.commit()