import frappe
from fleet_management.fleet_management.utils.courier_adapter import get_courier_adapter

@frappe.whitelist(allow_guest=True)
def steadfast_webhook():
	"""Handle Steadfast delivery status webhook"""
	try:
		payload = frappe.local.form_dict
		
		# Get Steadfast courier partner
		steadfast = frappe.db.get_value("Courier Partner", 
			{"partner_name": "Steadfast"}, "name")
		
		if steadfast:
			adapter = get_courier_adapter(steadfast)
			adapter.webhook_handler(payload)
			
		return {"status": "success"}
		
	except Exception as e:
		frappe.log_error(f"Steadfast webhook error: {str(e)}", "Webhook Error")
		return {"status": "error", "message": str(e)}

@frappe.whitelist(allow_guest=True) 
def pathao_webhook():
	"""Handle Pathao delivery status webhook"""
	try:
		payload = frappe.local.form_dict
		
		pathao = frappe.db.get_value("Courier Partner",
			{"partner_name": "Pathao"}, "name")
			
		if pathao:
			adapter = get_courier_adapter(pathao)
			adapter.webhook_handler(payload)
			
		return {"status": "success"}
		
	except Exception as e:
		frappe.log_error(f"Pathao webhook error: {str(e)}", "Webhook Error")
		return {"status": "error", "message": str(e)}