import frappe
from frappe import auth
import json

@frappe.whitelist(allow_guest=True)
def auth_login(username, password):
	"""Authenticate rider and return token"""
	try:
		login_manager = frappe.auth.LoginManager()
		login_manager.authenticate(username, password)
		login_manager.post_login()
		
		# Get rider details
		user = frappe.get_doc("User", username)
		rider = frappe.get_value("Rider", {"employee": user.name}, 
			["name", "rider_name", "phone", "current_hub"], as_dict=True)
		
		if not rider:
			frappe.throw("User is not a registered rider")
		
		# Generate API key/secret for mobile app
		api_key = frappe.generate_hash(length=15)
		api_secret = frappe.generate_hash(length=15)
		
		user.api_key = api_key
		user.api_secret = api_secret
		user.save(ignore_permissions=True)
		
		return {
			"token": api_key,
			"rider_id": rider.name,
			"rider_name": rider.rider_name,
			"phone": rider.phone,
			"hub": rider.current_hub
		}
	except Exception as e:
		frappe.throw(f"Authentication failed: {str(e)}")

@frappe.whitelist()
def assigned_deliveries(rider_id, date=None):
	"""Get deliveries assigned to rider"""
	if not date:
		date = frappe.utils.today()
	
	rider = frappe.get_doc("Rider", rider_id)
	deliveries = rider.get_assigned_deliveries(date)
	
	return deliveries

@frappe.whitelist()
def update_status(delivery_id, status, lat=None, lon=None, photo=None, signature=None, cod_collected=None, notes=None):
	"""Update delivery status from mobile app"""
	delivery_order = frappe.get_doc("Delivery Order", delivery_id)
	
	# Create tracking event
	tracking = frappe.get_doc({
		"doctype": "Shipment Tracking",
		"delivery_order": delivery_id,
		"event_type": status,
		"latitude": lat,
		"longitude": lon,
		"event_note": notes,
		"proof_image": photo,
		"signature": signature
	})
	tracking.insert()
	
	# Update COD if collected
	if status == "Delivered" and cod_collected:
		delivery_order.cod_amount = cod_collected
		delivery_order.save()
	
	return {"success": True, "message": f"Status updated to {status}"}

@frappe.whitelist()
def location_ping(rider_id, lat, lon, speed=None):
	"""Record rider location ping"""
	frappe.get_doc({
		"doctype": "Rider Location",
		"rider": rider_id,
		"latitude": lat,
		"longitude": lon,
		"speed": speed,
		"timestamp": frappe.utils.now()
	}).insert()
	
	return {"success": True}

@frappe.whitelist()
def get_route(delivery_id):
	"""Get delivery route information"""
	delivery = frappe.get_doc("Delivery Order", delivery_id)
	
	return {
		"delivery_id": delivery_id,
		"customer": delivery.customer,
		"address": delivery.delivery_address,
		"phone": delivery.contact_mobile,
		"cod_amount": delivery.cod_amount,
		"items": [{"item": item.item_name, "qty": item.qty} for item in delivery.items]
	}