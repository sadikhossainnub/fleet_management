import frappe
import requests
from .courier_adapter import CourierAdapter

class SteadfastAdapter(CourierAdapter):
	"""Steadfast courier integration"""
	
	def create_shipment(self, delivery_order):
		payload = {
			"invoice": delivery_order.name,
			"recipient_name": delivery_order.customer,
			"recipient_phone": delivery_order.contact_mobile,
			"recipient_address": delivery_order.delivery_address,
			"cod_amount": delivery_order.cod_amount or 0,
			"note": delivery_order.notes or ""
		}
		
		response = requests.post(
			f"{self.courier.api_base_url}/api/v1/create_order",
			json=payload,
			headers=self._get_headers()
		)
		
		if response.status_code == 200:
			data = response.json()
			if data.get("status") == 200:
				return {
					"tracking_number": data["data"]["consignment_id"],
					"status": "success"
				}
		
		frappe.throw(f"Steadfast API Error: {response.text}")
	
	def cancel_shipment(self, tracking_number):
		response = requests.post(
			f"{self.courier.api_base_url}/api/v1/cancel_order",
			json={"consignment_id": tracking_number},
			headers=self._get_headers()
		)
		return response.status_code == 200
	
	def get_shipment_status(self, tracking_number):
		response = requests.get(
			f"{self.courier.api_base_url}/api/v1/status_by_cid/{tracking_number}",
			headers=self._get_headers()
		)
		
		if response.status_code == 200:
			data = response.json()
			if data.get("status") == 200:
				return {
					"status": self._map_status(data["data"]["delivery_status"]),
					"current_status": data["data"]["delivery_status"]
				}
		return None
	
	def webhook_handler(self, payload):
		"""Handle Steadfast webhook"""
		consignment_id = payload.get("consignment_id")
		status = payload.get("delivery_status")
		
		if consignment_id and status:
			delivery_order = frappe.db.get_value("Delivery Order", 
				{"tracking_number": consignment_id}, "name")
			
			if delivery_order:
				frappe.get_doc({
					"doctype": "Shipment Tracking",
					"delivery_order": delivery_order,
					"event_type": self._map_status(status),
					"event_note": f"Steadfast status: {status}"
				}).insert()
	
	def _get_headers(self):
		return {
			"Api-Key": self.courier.get_password('api_key'),
			"Secret-Key": self.courier.get_password('api_secret'),
			"Content-Type": "application/json"
		}
	
	def _map_status(self, steadfast_status):
		"""Map Steadfast status to internal status"""
		mapping = {
			"pending": "Ready",
			"in_review": "Ready", 
			"cancelled": "Failed",
			"hold": "Ready",
			"partial_delivered": "In Transit",
			"delivered": "Delivered",
			"unknown_status": "In Transit",
			"delivery_cancelled": "Failed"
		}
		return mapping.get(steadfast_status.lower(), "In Transit")