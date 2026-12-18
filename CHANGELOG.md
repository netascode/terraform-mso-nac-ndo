# CHANGELOG

## 2.2.0

### New Features

- Add support for BGP interface peering under fabric connectivity (OSPF interface configuration is now optional)
- Add support for `ip_dataplane_learning` attribute under bridge domain and EPG subnets. Requires ND 4.3.
- Add support for Fabric Templates: PTP policy
- Add support for Tenant Templates: NetFlow exporter
- Add support for Tenant Templates: NetFlow monitor
- Add support for Tenant Templates: Route Control Route Map and Match Rule.
- Add support for BD DHCP policies, including `name_suffix` support
- Minimum required version of the `mso` provider is now `3.2.0`

### Bug Fixes

- Fix site-specific VLAN for service device interfaces allowing different interface VLANs configuration per site
- Fix fabric template deployment ordering to deploy it after PTP policy
- Fix PTP profile default values for announce, sync and delay intervals

## 2.1.0

### New Features

- Add support for ND 4.2. Tenant management is only supported for greenfield deployments. Brownfield tenants with remote users associations will fail.
- Add support for ND 4.3, including tenant management for brownfield deployments.
- Add support for Fabric Templates: Interface settings
- Add support for Fabric Templates: L3 domain
- Add support for Fabric Templates: Physical Domain
- Add support for Fabric Templates: SyncE interface policy
- Add support for Fabric Templates: VLAN pool
- Add support for Fabric Templates: MCP Global policy
- Add support for Tenant Tempaltes: Service device (PBR / L4-L7 service device clusters) 
- Add support for Service Chaining configuration under Schema Templates
- Add support for Tenant Templates: IGMP interface policy
- Add support for Tenant Templates: Netflow record policy
- Add support for Tenant Templates: Endpoint MAC tag policy
- Add support for Tenant Templates: MLD snooping policy
- Add support for Tenant Templates: L3out interface routing policy
- Add support for Tenant Templates: IP SLA track list
- Add support for Tenant Templates: Custom QoS policy
- Add support for Tenant Templates: DHCP option policy
- Add support for Tenant Templates: BGP peer prefix policy
- Add support for configuring enhanced LAG policy under EPG VMM domain association

### Bug Fixes

- Fix missing name suffix on tenant policy resources (DHCP relay, IP SLA, IP SLA track list, multicast route map, BGP peer prefix, DHCP option and custom QoS policies) and on EPG/external EPG references used in service graph connectors

## 2.0.0

- BREAKING CHANGE: Remove support for old DHCP relay and DHCP option policies 
- Add support for configuring new tenant policy templates: DHCP relay policies, IP SLA policies and multicast route maps (currently it is not supported to attach these policies in a schema template configuration)
- Add partial support for ND 4.1. In this version only working configurations are: schemas, tenant templates, tenants and site fabric connectivity. Other system level configurations are not backwards compatible.
- Add dependency between EPG Contract and EPG Subnet
- Add support to undeploy templates automatically when destroyed

## 1.2.1

- Fix L3out schema ID references for non-managed schemas

## 1.2.0

- Add support for custom `fabric_id` configuration
- Remove inter-dependency between managing schema configuration and deployment
- Ensure all unmanaged tenants can be referenced in schema templates
- Add workaround for configuring `redirect_policy` under contract with service graph in a multisite scenario


## 1.1.0

- Add attribute `undeploy_order` for NDO to allow for controlling ordered undeployment of templates within schema

## 1.0.1

- Fix handling of errors when merging invalid YAML content
- Fix merging of boolean values, where values of `false` were not merged consistently

## 1.0.0

- Add support for external TEP Pools
- Enhance contract filter chain with `policy_compression` attribute
- BREAKING CHANGE: Remove support for NDO 3.7
- Add support for NDO 4.3
- Add support for NDO 4.4
- Use Terraform functions to merge YAML content instead of data sources

## 0.9.3

- Add support for EP move detection mode under BD

## 0.9.2

- Enhance support for site-specific external EPGs
- Optimize retrieval of schema IDs
- Add support for FEX VPC static port configuration under EPG
- Add support for DHCP policies configuration under BD

## 0.9.1

- Add support for site-aware policy enforcement mode
- Add support for site-specific external EPG settings

## 0.9.0

- Add `custom_epg_name` attribute to EPG VMM domain

## 0.8.1

- Add support for NDO 4.2

## 0.8.0

- Add support for banner (`system_config`) configuration
- Add support for remote locations
- Add support for custom bridge domain MACs
- Add support for `no_default_gateway` and `primary` attributes to endpoint group subnets
- Switch from `mso_schema_site_anp_epg_static_port` to `mso_schema_site_anp_epg_bulk_staticport` resource
- Add `orchestrator_only` attribute to tenants
- Add `data_plane_learning` and `preferred_group` attributes to VRFs
- Add `multi_destination_flooding`, `unknown_ipv4_multicast` and `unknown_ipv6_multicast` attributes to bridge domains
- Add `node_type` attribute to service graph
- Add `type` attribute to template
- Add `description` attribute to template, bridge domain and endpoint group
- Support optional ordering of template deployment
- Add support for subport (breakout) EPG static ports

## 0.7.0

- Initial release
