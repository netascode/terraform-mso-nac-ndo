"""
Validation Rule: NDO subnet settings

Checks bridge domain and EPG subnets under ndo.schemas.templates against
constraints NDO enforces server-side that the schema cannot express.

Checks performed:
1. 'ip_dataplane_learning: false' is only valid on a host subnet, /32 for
   IPv4 or /128 for IPv6.

To add a check, write a function taking (subnet, path, details, prefix) and
returning a list of Violations, then append it to SUBNET_CHECKS. prefix starts
the message, it identifies a subnet the path cannot identify.

Two further NDO constraints are known but not implemented here, because both
depend on bridge domain attributes whose effective value comes from the
defaults, and nac-validate runs rules against the raw data model where an
unset attribute is simply absent:
  - 'ip_dataplane_learning: false' requires the bridge domain to set
    'l2_unknown_unicast: flood' and 'arp_flooding: true'
  - such a bridge domain requires 'intersite_bum_traffic: true'
"""

from nac_validate import RuleBase, Violation


def _list(parent, key):
    """Dict items of parent[key], tolerating a missing or null entry."""
    if not isinstance(parent, dict):
        return []
    return [i for i in (parent.get(key) or []) if isinstance(i, dict)]


# Key fields of subnets items, as in the list keys table of rule 101
SUBNET_KEYS = ("ip", "prefix")


def check_dataplane_learning_host_subnet(subnet, path, details, prefix):
    """ip_dataplane_learning: false is only allowed on /32 or /128 subnets."""
    if subnet.get("ip_dataplane_learning") is not False:
        return []
    ip = str(subnet.get("ip", ""))
    _, _, length = ip.partition("/")
    if length in ("32", "128"):
        return []
    return [
        Violation(
            message=(
                f"{prefix}'ip_dataplane_learning: false' is only valid on a /32 "
                "(IPv4) or /128 (IPv6) subnet"
            ),
            path=path,
            details={**details, "ip": ip},
        )
    ]


SUBNET_CHECKS = [check_dataplane_learning_host_subnet]


class Rule(RuleBase):
    id = "323"
    description = "Verify NDO bridge domain and EPG subnet settings"
    severity = "HIGH"

    title = "INVALID NDO SUBNET SETTINGS"
    affected_items_label = "NDO subnets with invalid settings"
    explanation = """\
NDO only accepts 'ip_dataplane_learning: false' on a host subnet, a /32 IPv4
or /128 IPv6 prefix. This applies to bridge domain and EPG subnets, at the
template and at the site level. Other subnets are rejected by NDO."""
    recommendation = """\
Disable IP data plane learning only on /32 or /128 subnets:

  ndo:
    schemas:
      - name: S1
        templates:
          - name: T1
            bridge_domains:
              - name: BD1
                subnets:
                  - ip: 10.1.1.1/24
                  - ip: 10.1.1.10/32
                    ip_dataplane_learning: false"""

    @classmethod
    def match(cls, inventory):
        violations = []
        for schema in _list(inventory.get("ndo") or {}, "schemas"):
            schema_name = schema.get("name")
            for template in _list(schema, "templates"):
                template_name = template.get("name")
                base = (
                    f"ndo.schemas[name={schema_name}].templates[name={template_name}]"
                )
                context = {"schema": schema_name, "template": template_name}
                for bd in _list(template, "bridge_domains"):
                    bd_path = f"{base}.bridge_domains[name={bd.get('name')}]"
                    bd_context = {**context, "bridge_domain": bd.get("name")}
                    violations += cls._subnets(bd, bd_path, bd_context)
                    for site in _list(bd, "sites"):
                        violations += cls._subnets(
                            site,
                            f"{bd_path}.sites[name={site.get('name')}]",
                            {**bd_context, "site": site.get("name")},
                        )
                for ap in _list(template, "application_profiles"):
                    for epg in _list(ap, "endpoint_groups"):
                        epg_path = (
                            f"{base}.application_profiles[name={ap.get('name')}]"
                            f".endpoint_groups[name={epg.get('name')}]"
                        )
                        epg_context = {
                            **context,
                            "application_profile": ap.get("name"),
                            "endpoint_group": epg.get("name"),
                        }
                        violations += cls._subnets(epg, epg_path, epg_context)
                        for site in _list(epg, "sites"):
                            violations += cls._subnets(
                                site,
                                f"{epg_path}.sites[name={site.get('name')}]",
                                {**epg_context, "site": site.get("name")},
                            )
        return violations

    @classmethod
    def _subnets(cls, parent, path, details):
        violations = []
        subnets = [
            (index, subnet)
            for index, subnet in enumerate(parent.get("subnets") or [])
            if isinstance(subnet, dict)
        ]
        selectors = {}
        for index, subnet in subnets:
            pairs = [
                f"{key}={subnet[key]}"
                for key in SUBNET_KEYS
                if subnet.get(key) is not None
                and not isinstance(subnet[key], (dict, list))
            ]
            selectors[index] = f"[{','.join(pairs)}]" if pairs else None
        selector_list = list(selectors.values())
        for index, subnet in subnets:
            selector = selectors[index]
            subnet_path = f"{path}.subnets"
            subnet_details = details
            if selector is not None:
                subnet_path += selector
            else:
                subnet_details = {**details, "index": index}
            # a subnet without ip or with a duplicate ip is identified by its
            # index, as the path does not tell it apart
            prefix = ""
            if selector is None or selector_list.count(selector) > 1:
                prefix = f"Subnet {index}: "
            for check in SUBNET_CHECKS:
                violations += check(subnet, subnet_path, subnet_details, prefix)
        return violations
