# selinux_core


## TODO

- Ask the team for input re: from where the vars for
  each project's `<service_name>_selinux_policies` should come.
  Currently supports `./defaults/`, and optional vars loaded
  and given precedence from each individual project/role.
- Container template needs `security_opt` label.
- Handle changes in policy. Necessary for updates and overrides.
  A modification to an existing policy rule routine needs developed
  if an existing policy must be changed or removed.
  (Note: destroy the existing domain; create new.)
- Determine "non-service" policy opportunities such as
  for the Ansible control and seed nodes.

### Completed

- Use kolla_ansible's rendered list of enabled services instead of local ***enabled_services** list.


## Requirements

Currently, services to be considered must be added to **enabled_selinux_services** in `./defaults/main.yml`

#### Tested OSs
-  Rocky Linux 9.5
- ansible_os_family == 'RedHat' and ansible_distribution_major_version | int >= 9

#### `security_opt` for
  A container must be instantiated with an appropriate `security_opt`
  label. Any existing container must recreated with the appropriate
  label included. For example:

```
    # 1.Stop and remove the old container
    docker stop <container_name>
    docker rm <container_name>

    # 2. Start a new one with the label
    docker run -d \
      --name <container_name> \
      --security-opt label=type:container_runtime_t \
      <image_name>
```

#### References:

- https://docs.docker.com/reference/cli/docker/container/run/#security-opt
- https://kubernetes.io/docs/concepts/security/linux-kernel-security-constraints/


## Docs

### Role Variables

To enable or disable the `selinux_core` routines:

- **enable_selinux_core** == <true|false>  # The default is "true".
  - Set to `false` in your site-specific `globals.yml` if your deployment environment is not yet ready to handle SELinux maintainance.

Variables for selinux_core are organized per service, but defined on a per-container basis.

- **kolla_selinux_policies_<service>**: There only needs to be one of these per service, but you can create policy for each individual service-related item if wanted. For example, prometheus had several related services, but you can create one set of policy that includes several selinux policy, ot one policy domain per "enabled_<service>" type.

All these could be under a single **prometheus** selinux domain:

  - kolla_prometheus
  - kolla_node_exporter
  - kolla_alertmanager

...and each policy will only be attached to the node type defined in the "domains:" var for each.

See `./defaults/example_policy_prometheus.yml` for an example policy format.


Initially, var come from files loaded in the `selinux_core/defaults/` directory. These can and likely should be the provenance of the individual module maintainers and should be removed from `./defaults/` when added to the individual roles's vars in the various `ansible-kolla/andible/roles/<role name>/defaults/` role defaults dirs.

### Customization

Any section can be customized for your deployments by adding site-specific variable overrides. For example, to enable SELinux for a specific service, you would add service-specific variables.

Example var to add to your service's variables might be:

    <enabled_selinux_service_name>_selinux_policies:

...using the example policy file noted above as a reference for format.

To override a default, add a section in your vars to provide the override values. For example:

**TODO: Document how to modify existing policy if an existing policy must be changed or removed.**

## Dependencies
Expects a
Tested on Rocky 9.6. YMMV.


License
-------

This content follows the parent [**kolla-ansible** package license](../../../LICENSE).

Author Information
------------------

Direct flogging and complaints for the initial build and architecture to Kurt Bendl.
