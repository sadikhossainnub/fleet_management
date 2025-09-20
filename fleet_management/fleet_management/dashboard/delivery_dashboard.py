import frappe

@frappe.whitelist()
def get_delivery_stats():
	"""Get delivery statistics for dashboard"""
	
	# Get counts by status
	status_counts = frappe.db.sql("""
		SELECT status, COUNT(*) as count
		FROM `tabDelivery Order`
		WHERE DATE(creation) = CURDATE()
		GROUP BY status
	""", as_dict=True)
	
	# Get COD outstanding
	cod_outstanding = frappe.db.sql("""
		SELECT SUM(cod_amount) as total
		FROM `tabDelivery Order`
		WHERE status = 'Delivered' 
		AND payment_method = 'COD'
		AND cod_amount > 0
	""")[0][0] or 0
	
	# Get delivery performance
	total_deliveries = frappe.db.count("Delivery Order", {"status": "Delivered"})
	on_time_deliveries = frappe.db.sql("""
		SELECT COUNT(*) 
		FROM `tabDelivery Order`
		WHERE status = 'Delivered'
		AND actual_delivery_date <= expected_delivery_date
	""")[0][0] or 0
	
	on_time_percentage = (on_time_deliveries / total_deliveries * 100) if total_deliveries > 0 else 0
	
	return {
		"status_counts": {item.status: item.count for item in status_counts},
		"cod_outstanding": cod_outstanding,
		"on_time_percentage": round(on_time_percentage, 2),
		"total_deliveries": total_deliveries
	}

@frappe.whitelist()
def get_rider_performance():
	"""Get rider performance metrics"""
	
	riders = frappe.db.sql("""
		SELECT 
			r.name,
			r.rider_name,
			COUNT(do.name) as total_deliveries,
			SUM(CASE WHEN do.status = 'Delivered' THEN 1 ELSE 0 END) as completed,
			SUM(CASE WHEN do.status = 'Failed' THEN 1 ELSE 0 END) as failed,
			SUM(do.cod_amount) as cod_collected
		FROM `tabRider` r
		LEFT JOIN `tabDelivery Order` do ON do.assigned_rider_or_courier = r.name
		WHERE DATE(do.creation) = CURDATE()
		GROUP BY r.name
		ORDER BY completed DESC
	""", as_dict=True)
	
	return riders