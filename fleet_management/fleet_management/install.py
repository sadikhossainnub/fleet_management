import frappe

def after_install():
	"""Setup after app installation"""
	
	# Create default roles
	create_roles()
	
	# Create default courier partners
	create_default_couriers()
	
	frappe.db.commit()

def create_roles():
	"""Create Fleet Management roles"""
	
	roles = [
		{
			"role_name": "Logistics Manager",
			"desk_access": 1
		},
		{
			"role_name": "Hub Manager", 
			"desk_access": 1
		},
		{
			"role_name": "Rider",
			"desk_access": 0
		},
		{
			"role_name": "Courier Admin",
			"desk_access": 1
		}
	]
	
	for role_data in roles:
		if not frappe.db.exists("Role", role_data["role_name"]):
			role = frappe.get_doc({
				"doctype": "Role",
				"role_name": role_data["role_name"],
				"desk_access": role_data["desk_access"]
			})
			role.insert()

def create_default_couriers():
	"""Create default courier partner records"""
	
	couriers = [
		{
			"partner_name": "Pathao",
			"partner_type": "Third-Party",
			"api_base_url": "https://api-hermes.pathao.com",
			"active": 1
		},
		{
			"partner_name": "RedX",
			"partner_type": "Third-Party", 
			"api_base_url": "https://openapi.redx.com.bd",
			"active": 1
		},
		{
			"partner_name": "Steadfast",
			"partner_type": "Third-Party",
			"api_base_url": "https://portal.steadfast.com.bd",
			"active": 1
		}
	]
	
	for courier_data in couriers:
		if not frappe.db.exists("Courier Partner", courier_data["partner_name"]):
			courier = frappe.get_doc({
				"doctype": "Courier Partner",
				**courier_data
			})
			courier.insert()