locals {
  unmanaged_schemas = [for schema in try(local.ndo.schemas, []) : schema if !var.manage_schemas && !var.manage_tenant_templates && !var.manage_fabric_templates && var.deploy_templates]
  deploy_templates = flatten([
    for schema in concat(local.schemas, local.unmanaged_schemas) : [
      for template in try(schema.templates, {}) : {
        key           = "${schema.name}/${template.name}"
        schema_name   = schema.name
        template_name = template.name
        deploy_order  = try(template.deploy_order, 1)
      }
    ]
  ])
}


resource "mso_schema_template_deploy_ndo" "template" {
  for_each            = { for template in local.deploy_templates : template.key => template if var.deploy_templates && template.deploy_order == 1 }
  schema_id           = var.manage_schemas ? mso_schema.schema[each.value.schema_name].id : local.schema_ids[each.value.schema_name].id
  template_name       = each.value.template_name
  undeploy_on_destroy = true

  depends_on = [
    mso_schema.schema,
    mso_schema_site.schema_site,
    mso_schema_site.schema_site1,
    mso_schema_site.schema_site2,
    mso_schema_site.schema_site3,
    mso_schema_template_filter_entry.schema_template_filter_entry,
    mso_schema_template_contract.schema_template_contract,
    mso_rest.schema_site_contract,
    mso_schema_template_contract_service_graph.schema_template_contract_service_graph,
    mso_schema_site_contract_service_graph.schema_site_contract_service_graph,
    mso_schema_template_vrf.schema_template_vrf,
    mso_schema_site_vrf.schema_site_vrf,
    mso_schema_template_vrf_contract.schema_template_vrf_contract,
    mso_schema_site_vrf_region.schema_site_vrf_region,
    mso_schema_template_bd.schema_template_bd,
    mso_schema_template_bd_dhcp_policy.schema_template_bd_dhcp_policy,
    mso_schema_site_bd.schema_site_bd,
    mso_schema_template_bd_subnet.schema_template_bd_subnet,
    mso_schema_site_bd_subnet.schema_site_bd_subnet,
    mso_schema_site_bd_l3out.schema_site_bd_l3out,
    mso_schema_template_anp.schema_template_anp,
    mso_schema_site_anp.schema_site_anp,
    mso_schema_template_anp_epg.schema_template_anp_epg,
    mso_schema_site_anp_epg.schema_site_anp_epg,
    mso_schema_template_anp_epg_contract.schema_template_anp_epg_contract,
    mso_schema_template_anp_epg_subnet.schema_template_anp_epg_subnet,
    mso_schema_site_anp_epg_subnet.schema_site_anp_epg_subnet,
    mso_schema_site_anp_epg_bulk_staticport.schema_site_anp_epg_bulk_staticport,
    mso_schema_site_anp_epg_static_leaf.schema_site_anp_epg_static_leaf,
    mso_schema_site_anp_epg_domain.schema_site_anp_epg_domain_physical,
    mso_schema_site_anp_epg_domain.schema_site_anp_epg_domain_vmware,
    mso_schema_site_anp_epg_selector.schema_site_anp_epg_selector,
    mso_schema_template_l3out.schema_template_l3out,
    mso_schema_template_external_epg.schema_template_external_epg,
    mso_schema_template_external_epg_contract.schema_template_external_epg_contract,
    mso_schema_template_external_epg_subnet.schema_template_external_epg_subnet,
    mso_schema_template_external_epg_selector.schema_template_external_epg_selector,
    mso_schema_site_external_epg.schema_site_external_epg,
    mso_schema_site_external_epg_selector.schema_site_external_epg_selector,
    mso_schema_template_service_graph.schema_template_service_graph,
    mso_schema_site_service_graph.schema_site_service_graph,
    mso_rest.schema_site_service_graph,
    mso_rest.provider_redirect_policy,
    mso_rest.consumer_redirect_policy,
    mso_schema_template_contract_service_chaining.schema_template_contract_service_chaining,
    mso_schema_template_deploy_ndo.service_device_template,
  ]
}

resource "mso_schema_template_deploy_ndo" "template2" {
  for_each            = { for template in local.deploy_templates : template.key => template if var.deploy_templates && template.deploy_order == 2 }
  schema_id           = var.manage_schemas ? mso_schema.schema[each.value.schema_name].id : local.schema_ids[each.value.schema_name].id
  template_name       = each.value.template_name
  undeploy_on_destroy = true

  depends_on = [mso_schema_template_deploy_ndo.template]
}

resource "mso_schema_template_deploy_ndo" "template3" {
  for_each            = { for template in local.deploy_templates : template.key => template if var.deploy_templates && template.deploy_order == 3 }
  schema_id           = var.manage_schemas ? mso_schema.schema[each.value.schema_name].id : local.schema_ids[each.value.schema_name].id
  template_name       = each.value.template_name
  undeploy_on_destroy = true

  depends_on = [
    mso_schema_template_deploy_ndo.template,
    mso_schema_template_deploy_ndo.template2,
  ]
}

locals {
  unmanaged_templates = [for template in try(local.ndo.tenant_templates.tenant_policies, []) : template if !var.manage_schemas && !var.manage_tenant_templates && !var.manage_fabric_templates && var.deploy_templates]
  deploy_tenant_templates = flatten([
    for template in try(concat(local.tenant_templates, local.unmanaged_templates), {}) : {
      key           = template.name
      template_name = template.name
      deploy_order  = try(template.deploy_order, 1)
    } if length(try(template.sites, [])) > 0
  ])
}

resource "mso_schema_template_deploy_ndo" "tenant_template" {
  for_each            = { for template in local.deploy_tenant_templates : template.key => template if var.deploy_templates && template.deploy_order == 1 }
  template_id         = var.manage_tenant_templates ? mso_template.tenant_template[each.value.template_name].id : local.template_ids[each.value.template_name].id
  template_type       = "tenant"
  template_name       = each.value.template_name
  undeploy_on_destroy = true

  depends_on = [
    mso_template.tenant_template,
    mso_tenant_policies_dhcp_relay_policy.tenant_policies_dhcp_relay_policy,
    mso_tenant_policies_ipsla_monitoring_policy.tenant_policies_ipsla_monitoring_policy,
    mso_tenant_policies_ipsla_track_list.tenant_policies_ipsla_track_list,
    mso_tenant_policies_route_map_policy_multicast.tenant_policies_route_map_policy_multicast,
    mso_tenant_policies_match_rule_policy.tenant_policies_match_rule_policy,
    mso_tenant_policies_route_map_policy_route_control.tenant_policies_route_map_policy_route_control,
    mso_tenant_policies_route_map_policy_route_control_context.tenant_policies_route_map_policy_route_control_context,
    mso_tenant_policies_bgp_peer_prefix_policy.tenant_policies_bgp_peer_prefix_policy,
    mso_tenant_policies_dhcp_option_policy.tenant_policies_dhcp_option_policy,
    mso_tenant_policies_custom_qos_policy.tenant_policies_custom_qos_policy,
    mso_tenant_policies_l3out_interface_routing_policy.tenant_policies_l3out_interface_routing_policy,
    mso_tenant_policies_mld_snooping_policy.tenant_policies_mld_snooping_policy,
    mso_tenant_policies_netflow_record.tenant_policies_netflow_record,
    mso_tenant_policies_netflow_exporter.tenant_policies_netflow_exporter,
    mso_tenant_policies_netflow_exporter_site.tenant_policies_netflow_exporter_site,
    mso_tenant_policies_netflow_monitor.tenant_policies_netflow_monitor,
    mso_tenant_policies_igmp_interface_policy.tenant_policies_igmp_interface_policy,
    mso_tenant_policies_endpoint_mac_tag_policy.tenant_policies_endpoint_mac_tag_policy,
  ]
}

resource "mso_schema_template_deploy_ndo" "tenant_template2" {
  for_each            = { for template in local.deploy_tenant_templates : template.key => template if var.deploy_templates && template.deploy_order == 2 }
  template_id         = var.manage_tenant_templates ? mso_template.tenant_template[each.value.template_name].id : local.template_ids[each.value.template_name].id
  template_type       = "tenant"
  template_name       = each.value.template_name
  undeploy_on_destroy = true

  depends_on = [mso_schema_template_deploy_ndo.tenant_template]
}

resource "mso_schema_template_deploy_ndo" "tenant_template3" {
  for_each            = { for template in local.deploy_tenant_templates : template.key => template if var.deploy_templates && template.deploy_order == 3 }
  template_id         = var.manage_tenant_templates ? mso_template.tenant_template[each.value.template_name].id : local.template_ids[each.value.template_name].id
  template_type       = "tenant"
  template_name       = each.value.template_name
  undeploy_on_destroy = true

  depends_on = [
    mso_schema_template_deploy_ndo.tenant_template,
    mso_schema_template_deploy_ndo.tenant_template2,
  ]
}

locals {
  unmanaged_fabric_templates = [for template in try(local.ndo.fabric_templates.fabric_policies, []) : template if !var.manage_schemas && !var.manage_tenant_templates && !var.manage_fabric_templates && var.deploy_templates]
  deploy_fabric_templates = flatten([
    for template in try(concat(local.fabric_templates, local.unmanaged_fabric_templates), {}) : {
      key           = template.name
      template_name = template.name
      deploy_order  = try(template.deploy_order, 1)
    }
  ])
}

resource "mso_schema_template_deploy_ndo" "fabric_template" {
  for_each            = { for template in local.deploy_fabric_templates : template.key => template if var.deploy_templates && template.deploy_order == 1 }
  template_id         = var.manage_fabric_templates ? mso_template.fabric_template[each.value.template_name].id : local.fabric_template_ids[each.value.template_name].id
  template_type       = "fabric_policy"
  template_name       = each.value.template_name
  undeploy_on_destroy = true

  depends_on = [
    mso_template.fabric_template,
    mso_fabric_policies_vlan_pool.fabric_policies_vlan_pool,
    mso_fabric_policies_physical_domain.fabric_policies_physical_domain,
    mso_fabric_policies_l3_domain.fabric_policies_l3_domain,
    mso_fabric_policies_mcp_global_policy.fabric_policies_mcp_global_policy,
    # mso_fabric_policies_macsec_policy.fabric_policies_macsec_policy,
    mso_fabric_policies_synce_interface_policy.fabric_policies_synce_interface_policy,
    mso_fabric_policies_node_settings.fabric_policies_node_settings,
    mso_fabric_policies_interface_setting.fabric_policies_interface_setting,
    mso_fabric_policies_ptp_policy.fabric_policies_ptp_policy,
    mso_fabric_policies_ptp_policy_profile.fabric_policies_ptp_policy_profile,
  ]
}

resource "mso_schema_template_deploy_ndo" "fabric_template2" {
  for_each            = { for template in local.deploy_fabric_templates : template.key => template if var.deploy_templates && template.deploy_order == 2 }
  template_id         = var.manage_fabric_templates ? mso_template.fabric_template[each.value.template_name].id : local.fabric_template_ids[each.value.template_name].id
  template_type       = "fabric_policy"
  template_name       = each.value.template_name
  undeploy_on_destroy = true

  depends_on = [mso_schema_template_deploy_ndo.fabric_template]
}

resource "mso_schema_template_deploy_ndo" "fabric_template3" {
  for_each            = { for template in local.deploy_fabric_templates : template.key => template if var.deploy_templates && template.deploy_order == 3 }
  template_id         = var.manage_fabric_templates ? mso_template.fabric_template[each.value.template_name].id : local.fabric_template_ids[each.value.template_name].id
  template_type       = "fabric_policy"
  template_name       = each.value.template_name
  undeploy_on_destroy = true

  depends_on = [
    mso_schema_template_deploy_ndo.fabric_template,
    mso_schema_template_deploy_ndo.fabric_template2,
  ]
}

locals {
  unmanaged_service_devices = [for template in try(local.ndo.tenant_templates.service_devices, []) : template if !var.manage_tenant_templates && var.deploy_templates && !var.manage_schemas && !var.manage_fabric_templates]
  deploy_service_device_templates = flatten([
    for template in try(concat(local.service_device_templates, local.unmanaged_service_devices), {}) : {
      key           = template.name
      template_name = template.name
    } if var.deploy_templates && length(try(template.sites, [])) > 0
  ])
}

resource "mso_schema_template_deploy_ndo" "service_device_template" {
  for_each            = { for template in local.deploy_service_device_templates : template.key => template if var.deploy_templates }
  template_id         = var.manage_tenant_templates ? mso_template.service_device_template[each.value.template_name].id : local.service_device_template_ids[each.value.template_name].id
  template_type       = "service_device"
  template_name       = each.value.template_name
  undeploy_on_destroy = true

  depends_on = [
    mso_service_device_cluster_site.service_device_cluster_site,
  ]
}

