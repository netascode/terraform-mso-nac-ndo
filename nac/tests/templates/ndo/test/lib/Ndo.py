# Copyright: (c) 2023, Daniel Schmidt <danischm@cisco.com>

# mypy: ignore-errors

from typing import ClassVar

from robot.api.deco import keyword
from robot.libraries.BuiltIn import BuiltIn

__version__ = "0.2.0"

API_ENDPOINT_MAPPINGS = {
    "users": {
        "container": None,
        "key": "loginID",
        "id_key": "userID",
        "api_version": "v2",
    },
    "sites": {
        "container": "sites",
        "key": "common.name",
        "api_version": "v2",
    },
    "tenants": {
        "container": "tenants",
        "key": "name",
    },
    "schemas/list-identity": {
        "container": "schemas",
        "key": "displayName",
    },
    "templates/summaries": {
        "container": None,
        "key": "templateName",
        "id_key": "templateId",
    },
    "schemas/templates/anps/epgs": {
        "container": "epg",
        "key": "name",
        "id_key": "uuid",
        # This will require special handling for hierarchical lookup
    },
    "schemas/templates/externalEpgs": {
        "container": "externalEpg",
        "key": "name",
        "id_key": "uuid",
    },
    "schemas/templates/bds": {
        "container": "bd",
        "key": "name",
        "id_key": "uuid",
    },
    "schemas/templates/vrfs": {
        "container": "vrf",
        "key": "name",
        "id_key": "uuid",
    },
    "tenant_templates/ipslaMonitoringPolicies": {
        "container": "ipslaMonitoringPolicy",
        "key": "name",
        "id_key": "uuid",
    },
    "tenant_templates/mcastRouteMapPolicies": {
        "container": "mcastRouteMapPolicy",
        "key": "name",
        "id_key": "uuid",
    },
    "tenant_templates/matchRulePolicies": {
        "container": "matchRulePolicy",
        "key": "name",
        "id_key": "uuid",
    },
    "tenant_templates/netFlowRecords": {
        "container": "netFlowRecord",
        "key": "name",
        "id_key": "uuid",
    },
    "tenant_templates/netFlowExporters": {
        "container": "netFlowExporter",
        "key": "name",
        "id_key": "uuid",
    },
    "tenant_templates/dhcpRelayPolicies": {
        "container": "dhcpRelayPolicy",
        "key": "name",
        "id_key": "uuid",
    },
    "tenant_templates/dhcpOptionPolicies": {
        "container": "dhcpOptionPolicy",
        "key": "name",
        "id_key": "uuid",
    },
    "templates/serviceDeviceClusters": {
        "container": "devices",
        "key": "name",
        "id_key": "uuid",
    },
}


class Ndo:
    ROBOT_LIBRARY_VERSION = __version__
    ROBOT_LIBRARY_SCOPE = "GLOBAL"

    def __init__(self, session_name: str):
        self.session_name = session_name
        self.lookup_cache = {}
        self.builtin = BuiltIn()

    def _query_objs(self, path, key=None, api_version="v1", **kwargs):
        """Retrieve objects via REST GET and optionally filter by key"""

        # Handle hierarchical schema nested lookups
        if path in [
            "schemas/templates/anps/epgs",
            "schemas/templates/externalEpgs",
            "schemas/templates/bds",
            "schemas/templates/vrfs",
        ]:
            return self._query_schema_nested(key, path)

        # Handle tenant policy nested lookups
        if path == "tenant_templates/ipslaMonitoringPolicies":
            return self._query_tenant_policy(
                key, "ipslaMonitoringPolicies", "tenantPolicy"
            )
        if path == "tenant_templates/mcastRouteMapPolicies":
            return self._query_tenant_policy(
                key, "mcastRouteMapPolicies", "tenantPolicy"
            )
        if path == "tenant_templates/matchRulePolicies":
            return self._query_tenant_policy(key, "matchRulePolicies", "tenantPolicy")
        if path == "tenant_templates/netFlowRecords":
            return self._query_tenant_policy(key, "netFlowRecords", "tenantPolicy")
        if path == "tenant_templates/netFlowExporters":
            return self._query_tenant_policy(key, "netFlowExporters", "tenantPolicy")
        if path == "tenant_templates/dhcpRelayPolicies":
            return self._query_tenant_policy(key, "dhcpRelayPolicies", "tenantPolicy")
        if path == "tenant_templates/dhcpOptionPolicies":
            return self._query_tenant_policy(key, "dhcpOptionPolicies", "tenantPolicy")

        # Handle service device cluster lookups
        if path == "templates/serviceDeviceClusters":
            return self._query_tenant_policy(key, "devices", "serviceDevice")

        found = []
        resp = self.builtin.run_keyword(
            "Get On Session", self.session_name, "/mso/api/" + api_version + "/" + path
        )
        objs = resp.json()

        if objs == {}:
            return found

        if key is not None and key not in objs:
            raise LookupError(f"Key '{key}' missing from data")

        if key is None and isinstance(objs, list):
            return objs
        if key is None:
            return [objs]
        if not isinstance(objs[key], list):
            return [objs[key]]
        for obj in objs[key]:
            for kw_key, kw_value in kwargs.items():
                if kw_value is None:
                    continue
                if obj[kw_key] != kw_value:
                    break
            else:
                found.append(obj)
        return found

    def _query_schema_nested(self, search_key, path):
        """Handle nested schema object queries (EPG, external EPG, BD)"""
        if search_key is None:
            return []

        key_parts = search_key.split("/")

        if path == "schemas/templates/anps/epgs":
            if len(key_parts) != 4:
                raise ValueError(
                    f"EPG key must be in format 'schema_name/template_name/anp_name/epg_name', got: '{search_key}'"
                )
            schema_name, template_name, anp_name, epg_name = key_parts
        elif path == "schemas/templates/externalEpgs":
            if len(key_parts) != 3:
                raise ValueError(
                    f"External EPG key must be in format 'schema_name/template_name/external_epg_name', got: '{search_key}'"
                )
            schema_name, template_name, _ = key_parts
        elif path == "schemas/templates/bds":
            if len(key_parts) != 3:
                raise ValueError(
                    f"BD key must be in format 'schema_name/template_name/bd_name', got: '{search_key}'"
                )
            schema_name, template_name, _ = key_parts
        elif path == "schemas/templates/vrfs":
            if len(key_parts) != 3:
                raise ValueError(
                    f"VRF key must be in format 'schema_name/template_name/vrf_name', got: '{search_key}'"
                )
            schema_name, template_name, _ = key_parts
        else:
            raise ValueError(f"Unsupported path type: '{path}'")

        # Resolve schema_name to schema_id
        schema_obj = self._lookup("schemas/list-identity", schema_name, use_cache=True)
        if not schema_obj or "id" not in schema_obj:
            raise LookupError(f"Failed to resolve schema '{schema_name}' to ID")
        schema_id = schema_obj["id"]

        # Construct the full API path
        if path == "schemas/templates/anps/epgs":
            api_path = f"schemas/{schema_id}/templates/{template_name}/anps/{anp_name}/epgs/{epg_name}"
            container_key = "epg"
        elif path == "schemas/templates/externalEpgs":
            api_path = f"schemas/{schema_id}/templates/{template_name}/externalEpgs/{key_parts[2]}"
            container_key = "externalEpg"
        elif path == "schemas/templates/bds":
            api_path = (
                f"schemas/{schema_id}/templates/{template_name}/bds/{key_parts[2]}"
            )
            container_key = "bd"
        elif path == "schemas/templates/vrfs":
            api_path = (
                f"schemas/{schema_id}/templates/{template_name}/vrfs/{key_parts[2]}"
            )
            container_key = "vrf"

        # Make the API call
        resp = self.builtin.run_keyword(
            "Get On Session", self.session_name, "/mso/api/v1/" + api_path
        )

        if resp.status_code != 200:
            raise RuntimeError(
                f"Failed to query {api_path}: status {resp.status_code}, response: {resp.text}"
            )

        result = resp.json()

        if container_key in result:
            return [result[container_key]]
        else:
            return []

    TEMPLATE_TYPE_ROOTS: ClassVar[dict[str, str]] = {
        "tenantPolicy": "tenantPolicyTemplate",
        "serviceDevice": "deviceTemplate",
    }

    def _query_tenant_policy(self, search_key, policy_field, template_type):
        """Handle nested template queries (e.g. ipslaMonitoringPolicies, service device clusters)"""
        if search_key is None:
            return []

        key_parts = search_key.split("/")
        if len(key_parts) != 2:
            raise ValueError(
                f"Key must be in format 'template_name/object_name', got: '{search_key}'"
            )
        template_name, policy_name = key_parts

        # Resolve template_name to template_id, filtering by template_type
        template_objs = self._query_objs("templates/summaries")
        template_obj = None
        for obj in template_objs:
            if (
                obj.get("templateName") == template_name
                and obj.get("templateType") == template_type
            ):
                template_obj = obj
                break

        if not template_obj or "templateId" not in template_obj:
            raise LookupError(f"Failed to resolve template '{template_name}' to ID")

        template_id = template_obj["templateId"]

        # Get full template data
        resp = self.builtin.run_keyword(
            "Get On Session", self.session_name, "/mso/api/v1/templates/" + template_id
        )

        if resp.status_code != 200:
            raise RuntimeError(
                f"Failed to query template {template_id}: status {resp.status_code}, response: {resp.text}"
            )

        template_data = resp.json()

        # Extract objects from <template_root>.template.<policy_field>
        template_root = self.TEMPLATE_TYPE_ROOTS.get(template_type, template_type)
        policies = (
            template_data.get(template_root, {})
            .get("template", {})
            .get(policy_field, [])
        )

        for policy in policies:
            if policy.get("name") == policy_name:
                return [policy]

        return []

    def _lookup(self, path, search_key, use_cache=True, template_type=None):
        """Lookup object by key either from a cache or via REST GET"""

        def check_cache(key):
            for obj in self.lookup_cache.get(path, []):
                keys = key.split(".")
                if (
                    search_key is None
                    or obj.get(key) == search_key
                    or len(keys) == 2
                    and obj.get(keys[0]).get(keys[1]) == search_key
                ):
                    if (
                        template_type is not None
                        and obj.get("templateType") != template_type
                    ):
                        continue
                    return obj
            return None

        # Handle schema nested and tenant policy lookups specially
        if path in [
            "schemas/templates/anps/epgs",
            "schemas/templates/externalEpgs",
            "schemas/templates/bds",
            "schemas/templates/vrfs",
            "tenant_templates/ipslaMonitoringPolicies",
            "tenant_templates/mcastRouteMapPolicies",
            "tenant_templates/matchRulePolicies",
            "tenant_templates/netFlowRecords",
            "tenant_templates/netFlowExporters",
            "tenant_templates/dhcpRelayPolicies",
            "tenant_templates/dhcpOptionPolicies",
            "templates/serviceDeviceClusters",
        ]:
            # For composite key lookups, call _query_objs with the actual search_key
            if use_cache and path in self.lookup_cache:
                # Check if we already have the result in cache
                for obj in self.lookup_cache[path]:
                    if (
                        obj.get("name") == search_key.split("/")[-1]
                    ):  # Match by final name part
                        return obj

            # Query for the specific composite key
            result = self._query_objs(path, key=search_key)
            if not self.lookup_cache.get(path):
                self.lookup_cache[path] = []
            if result:
                self.lookup_cache[path].extend(
                    result if isinstance(result, list) else [result]
                )
                return result[0] if isinstance(result, list) else result
            return {}

        # Original logic for non-composite lookups
        container = API_ENDPOINT_MAPPINGS.get(path, {}).get("container")
        key = API_ENDPOINT_MAPPINGS.get(path, {}).get("key")
        obj = check_cache(key)
        if obj and use_cache:
            return obj
        self.lookup_cache[path] = self._query_objs(
            path,
            key=container,
            api_version=API_ENDPOINT_MAPPINGS.get(path, {}).get("api_version", "v1"),
        )
        obj = check_cache(key)
        if obj:
            return obj
        return {}

    @keyword("NDO Lookup")
    def lookup(self, path, key, template_type=None, field=None):
        """Look up an object and return one of its fields.

        By default the object's ID is returned. `field` selects a different
        field instead and may be a dotted path (e.g. common.siteId), which is
        needed for values ND assigns itself, such as the APIC site ID.
        """
        key_id = field or API_ENDPOINT_MAPPINGS.get(path, {}).get("id_key", "id")
        obj = self._lookup(path, key, template_type=template_type)
        for part in key_id.split("."):
            if not isinstance(obj, dict):
                return None
            obj = obj.get(part)
        return obj
