import frappe
import requests

def send_sms(phone, message):
	"""Send SMS notification"""
	settings = frappe.get_single("Fleet Management Settings")
	
	if not settings.sms_enabled:
		return
	
	# Clean phone number
	if phone.startswith('01'):
		phone = '+880' + phone[1:]
	
	try:
		# Example for BulkSMSBD
		response = requests.post(
			settings.sms_api_url,
			data={
				"api_key": settings.get_password("sms_api_key"),
				"senderid": settings.sms_sender_id,
				"number": phone,
				"message": message
			}
		)
		
		if response.status_code == 200:
			frappe.log_error(f"SMS sent to {phone}: {message}", "SMS Success")
		else:
			frappe.log_error(f"SMS failed to {phone}: {response.text}", "SMS Error")
			
	except Exception as e:
		frappe.log_error(f"SMS Error: {str(e)}", "SMS Error")

def send_whatsapp(phone, message):
	"""Send WhatsApp notification"""
	settings = frappe.get_single("Fleet Management Settings")
	
	if not settings.whatsapp_enabled:
		return
	
	# WhatsApp Cloud API implementation
	try:
		headers = {
			"Authorization": f"Bearer {settings.get_password('whatsapp_token')}",
			"Content-Type": "application/json"
		}
		
		payload = {
			"messaging_product": "whatsapp",
			"to": phone,
			"type": "text",
			"text": {"body": message}
		}
		
		response = requests.post(
			f"https://graph.facebook.com/v17.0/{settings.whatsapp_phone_id}/messages",
			json=payload,
			headers=headers
		)
		
		if response.status_code == 200:
			frappe.log_error(f"WhatsApp sent to {phone}: {message}", "WhatsApp Success")
		else:
			frappe.log_error(f"WhatsApp failed to {phone}: {response.text}", "WhatsApp Error")
			
	except Exception as e:
		frappe.log_error(f"WhatsApp Error: {str(e)}", "WhatsApp Error")