selinux
=========


TODO
----
- Ensure container template has option to include `security_opt` labels.
- Use kolla_ansible's rendered list of enabled services instead of local *enabled_services** list.
- Ask the team for input re: from where the vars for
  each project's `selinux_policies_<service>` should come.
  Could be here, but an optional var from each individual
  project may be better.
- Handle changes in policy. Necessary for updates and overrides. (destroy existing domain; re-create new.)


Requirements
------------

Currently, services to be considered must be added to **enabled_selinux_services** in `./defaults/main.yml`

**Tested OSs:**
-  Rocky Linux 9.5
- ansible_os_family == 'RedHat' and ansible_distribution_major_version | int >= 9

- **security_opt**:
  A container must be instantiated with an appropriate `security_opt` label. Any existing container must recreated with the label included. For example:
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

### References:
- https://docs.docker.com/reference/cli/docker/container/run/#security-opt
- https://kubernetes.io/docs/concepts/security/linux-kernel-security-constraints/


Role Variables
--------------

To enable or disable the `selinux_core` routines:

- **kolla_enable_selinux** == <true|false>  # The default is "true".
  - Set to `false` in your site-specific `globals.yml` if your deployment environment is not yet ready to handle SELinux maintainance.

Variables for selinux_core are organized per service, but defined on a per-container basis.

'domain': 'kolla_prometheus_t',
'domain': 'kolla_node_exporter_t'
'domain': 'kolla_alertmanager_t'



Dependencies
------------

Initially, var come from files loaded in the `selinux_core/defaults/` directory. These can and likely should be the provenance of the individual module maintainers and should be removed from `./defaults/` when added to the individual roles's vars in the various `ansible-kolla/andible/roles/<role name>/defaults/` role defaults dirs.

Any section can be customized for your deployments by adding site-specific `globals.yml` entries. For example, to disable SELinux for a specific service, you would add the following to your `globals.yml`:

    TODO: Document how to disable installing an SELinux domain for a specific service.

To override a default, add a section in your globals.yml to provide the override vars. For example:

    TODO: Document how to override an SELinux domain for a specific service.


License
-------

This content follows the parent [**kolla-ansible** package license](../../../LICENSE).

Author Information
------------------

Initial build:  KurtB for StackHPC.
