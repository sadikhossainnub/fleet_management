import frappe
import requests
from abc import ABC, abstractmethod
from .steadfast_adapter import SteadfastAdapter

class CourierAdapter(ABC):
	"""Abstract base class for courier integrations"""
	
	def __init__(self, courier_partner):
		self.courier = frappe.get_doc("Courier Partner", courier_partner)
	
	@abstractmethod
	def create_shipment(self, delivery_order):
		"""Create shipment and return tracking number"""
		pass
	
	@abstractmethod
	def cancel_shipment(self, tracking_number):
		"""Cancel shipment"""
		pass
	
	@abstractmethod
	def get_shipment_status(self, tracking_number):
		"""Get current shipment status"""
		pass
	
	@abstractmethod
	def webhook_handler(self, payload):
		"""Handle webhook from courier"""
		pass

class PathaoAdapter(CourierAdapter):
	"""Pathao courier integration"""
	
	def create_shipment(self, delivery_order):
		payload = {
			"store_id": 1,
			"merchant_order_id": delivery_order.name,
			"recipient_name": delivery_order.customer,
			"recipient_phone": delivery_order.contact_mobile,
			"recipient_address": delivery_order.delivery_address,
			"item_type": 1,
			"special_instruction": delivery_order.notes or "",
			"item_quantity": sum([item.qty for item in delivery_order.items]),
			"item_weight": delivery_order.total_weight,
			"amount_to_collect": delivery_order.cod_amount or 0,
			"item_description": "Order items"
		}
		
		response = requests.post(
			f"{self.courier.api_base_url}/aladdin/api/v1/orders",
			json=payload,
			headers=self._get_headers()
		)
		
		if response.status_code == 200:
			data = response.json()
			return {
				"tracking_number": data.get("consignment_id"),
				"status": "success"
			}
		else:
			frappe.throw(f"Pathao API Error: {response.text}")
	
	def cancel_shipment(self, tracking_number):
		"""Cancel Pathao shipment"""
		response = requests.put(
			f"{self.courier.api_base_url}/aladdin/api/v1/orders/{tracking_number}/cancel",
			headers=self._get_headers()
		)
		return response.status_code == 200
	
	def get_shipment_status(self, tracking_number):
		response = requests.get(
			f"{self.courier.api_base_url}/aladdin/api/v1/orders/{tracking_number}",
			headers=self._get_headers()
		)
		
		if response.status_code == 200:
			return response.json()
		return None
	
	def webhook_handler(self, payload):
		"""Handle Pathao webhook"""
		consignment_id = payload.get("consignment_id")
		status = payload.get("order_status")
		
		if consignment_id and status:
			delivery_order = frappe.db.get_value("Delivery Order",
				{"tracking_number": consignment_id}, "name")
			
			if delivery_order:
				frappe.get_doc({
					"doctype": "Shipment Tracking",
					"delivery_order": delivery_order,
					"event_type": self._map_pathao_status(status),
					"event_note": f"Pathao status: {status}"
				}).insert()
	
	def _map_pathao_status(self, pathao_status):
		"""Map Pathao status to internal status"""
		mapping = {
			"Pickup_Request_Placed": "Ready",
			"Picked_Up": "Picked",
			"In_Transit": "In Transit",
			"Delivered": "Delivered",
			"Cancelled": "Failed",
			"Returned": "Returned"
		}
		return mapping.get(pathao_status, "In Transit")
	
	def _get_headers(self):
		return {
			"Authorization": f"Bearer {self.courier.get_password('api_key')}",
			"Content-Type": "application/json",
			"Accept": "application/json"
		}

class RedXAdapter(CourierAdapter):
	"""RedX courier integration"""
	
	def create_shipment(self, delivery_order):
		# RedX specific implementation
		pass
	
	def cancel_shipment(self, tracking_number):
		pass
	
	def get_shipment_status(self, tracking_number):
		pass
	
	def webhook_handler(self, payload):
		pass

def get_courier_adapter(courier_partner_name):
	"""Factory method to get appropriate courier adapter"""
	courier = frappe.get_doc("Courier Partner", courier_partner_name)
	
	adapters = {
		"Pathao": PathaoAdapter,
		"RedX": RedXAdapter,
		"Steadfast": SteadfastAdapter
	}
	
	adapter_class = adapters.get(courier.partner_name)
	if adapter_class:
		return adapter_class(courier_partner_name)
	else:
		frappe.throw(f"No adapter found for courier: {courier.partner_name}")