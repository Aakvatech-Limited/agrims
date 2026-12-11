import frappe

no_cache = 1


def get_context():
	"""Boot data for the offline field capture page."""
	return frappe._dict(
		{
			"boot": frappe._dict(
				{
					"user": frappe.session.user,
					"site_name": frappe.local.site,
					"csrf_token": frappe.sessions.get_csrf_token(),
				}
			)
		}
	)
