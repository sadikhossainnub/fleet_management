frappe.ui.form.on('Delivery Order', {
	refresh: function(frm) {
		// Add courier shipment button
		if (frm.doc.delivery_type === '3rd Party Courier' && 
			frm.doc.preferred_courier && 
			!frm.doc.tracking_number && 
			frm.doc.docstatus === 1) {
			
			frm.add_custom_button(__('Create Shipment'), function() {
				frappe.call({
					method: 'fleet_management.fleet_management.utils.shipment.create_courier_shipment',
					args: {
						delivery_order_name: frm.doc.name
					},
					callback: function(r) {
						if (r.message && r.message.success) {
							frm.reload_doc();
						}
					}
				});
			}, __('Courier'));
		}
		
		// Add sync status button
		if (frm.doc.tracking_number && 
			frm.doc.preferred_courier && 
			frm.doc.status !== 'Delivered') {
			
			frm.add_custom_button(__('Sync Status'), function() {
				frappe.call({
					method: 'fleet_management.fleet_management.utils.shipment.sync_shipment_status',
					args: {
						delivery_order_name: frm.doc.name
					},
					callback: function(r) {
						frm.reload_doc();
					}
				});
			}, __('Courier'));
		}
	},
	
	delivery_type: function(frm) {
		// Clear courier fields when delivery type changes
		if (frm.doc.delivery_type !== '3rd Party Courier') {
			frm.set_value('preferred_courier', '');
			frm.set_value('tracking_number', '');
		}
	}
});