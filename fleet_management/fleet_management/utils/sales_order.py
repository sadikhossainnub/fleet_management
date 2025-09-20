import frappe

def create_delivery_order(doc, method):
	"""Auto-create delivery order when sales order is submitted"""
	
	if doc.doctype != "Sales Order":
		return
	
	# Check if delivery order already exists
	existing = frappe.db.exists("Delivery Order", {"linked_sales_order": doc.name})
	if existing:
		return
	
	# Get customer address and contact
	customer_address = get_customer_address(doc.customer)
	customer_contact = get_customer_contact(doc.customer)
	
	# Create delivery order
	delivery_order = frappe.get_doc({
		"doctype": "Delivery Order",
		"linked_sales_order": doc.name,
		"customer": doc.customer,
		"delivery_address": customer_address,
		"contact_mobile": customer_contact,
		"delivery_type": "Internal Fleet",  # Default
		"payment_method": "COD" if doc.payment_terms_template else "Prepaid",
		"cod_amount": doc.grand_total if doc.payment_terms_template else 0,
		"expected_delivery_date": frappe.utils.add_days(doc.delivery_date or frappe.utils.today(), 1),
		"items": []
	})
	
	# Add items
	total_weight = 0
	for item in doc.items:
		item_weight = frappe.db.get_value("Item", item.item_code, "weight_per_unit") or 0
		total_weight += item_weight * item.qty
		
		delivery_order.append("items", {
			"item_code": item.item_code,
			"item_name": item.item_name,
			"qty": item.qty,
			"weight": item_weight * item.qty,
			"value": item.amount
		})
	
	delivery_order.total_weight = total_weight
	delivery_order.insert()
	
	frappe.msgprint(f"Delivery Order {delivery_order.name} created successfully")

def get_customer_address(customer):
	"""Get primary address for customer"""
	address = frappe.db.sql("""
		SELECT parent FROM `tabDynamic Link`
		WHERE link_doctype = 'Customer' 
		AND link_name = %s
		AND parenttype = 'Address'
		AND is_primary_address = 1
		LIMIT 1
	""", customer)
	
	return address[0][0] if address else None

def get_customer_contact(customer):
	"""Get primary mobile number for customer"""
	contact = frappe.db.sql("""
		SELECT c.mobile_no FROM `tabContact` c
		JOIN `tabDynamic Link` dl ON dl.parent = c.name
		WHERE dl.link_doctype = 'Customer'
		AND dl.link_name = %s
		AND c.is_primary_contact = 1
		LIMIT 1
	""", customer)
	
	return contact[0][0] if contact else None