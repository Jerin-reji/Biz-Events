# BizAxl Event Platform SPA
# This disables Frappe auth requirement and caching for the public-facing SPA

no_cache = 1

def get_context(context):
    context.no_cache = 1
    context.show_sidebar = False
