import frappe
from frappe.model.document import Document
import json
import requests

class CourierPartner(Document):
	def validate(self):
		if self.mapping_rules:
			try:
				json.loads(self.mapping_rules)
			except json.JSONDecodeError:
				frappe.throw("Invalid JSON in Mapping Rules")
	
	def create_shipment(self, delivery_order):
		"""Create shipment with courier partner"""
		if not self.api_base_url or not self.api_key:
			frappe.throw(f"API configuration missing for {self.partner_name}")
		
		payload = self.prepare_shipment_payload(delivery_order)
		
		try:
			response = requests.post(
				f"{self.api_base_url}/shipments",
				json=payload,
				headers=self.get_api_headers(),
				timeout=30
			)
			response.raise_for_status()
			return response.json()
		except requests.RequestException as e:
			frappe.log_error(f"Courier API Error: {str(e)}", "Courier Integration")
			frappe.throw(f"Failed to create shipment: {str(e)}")
	
	def prepare_shipment_payload(self, delivery_order):
		"""Prepare payload for courier API"""
		return {
			"order_id": delivery_order.name,
			"pickup_address": self.get_pickup_address(),
			"delivery_address": delivery_order.delivery_address,
			"receiver_name": delivery_order.customer,
			"receiver_phone": delivery_order.contact_mobile,
			"weight_kg": delivery_order.total_weight,
			"value": delivery_order.cod_amount or 0,
			"service_type": "HOME"
		}
	
	def get_api_headers(self):
		"""Get API headers for authentication"""
		return {
			"Authorization": f"Bearer {self.get_password('api_key')}",
			"Content-Type": "application/json"
		}
	
	def get_pickup_address(self):
		"""Get default pickup address"""
		# Return first pickup point or company address
		if self.pickup_points:
			return self.pickup_points[0].address
		return frappe.db.get_single_value("Company", "company_address")