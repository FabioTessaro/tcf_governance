"""Public backend surface of tcf_governance (BE-INT-001).

Other apps that list tcf_governance in `required_apps` may import only from this
package: read-only helpers, the settings accessor, role constants, capability
providers and pydantic models. It never returns doctype objects (BE-INT-002).
"""
