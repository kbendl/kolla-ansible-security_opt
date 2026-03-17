#!/usr/bin/env python3
import sys
import re

def parse_te_file(filepath):
    domains = {}
    current_domain = None
    in_require_block = False

    with open(filepath, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue

            # Detect require block
            if line.startswith('require {'):
                in_require_block = True
                continue
            if in_require_block and line == '}':
                in_require_block = False
                continue

            # Process require statements
            if in_require_block:
                # We extract the target domain from the require block later based on allow rules
                continue

            # Process allow rules
            if line.startswith('allow '):
                # Example: allow kolla_nova_compute_t nfs_t:dir { read search };
                parts = line.split()
                if len(parts) >= 4 and parts[1].startswith('kolla_'):
                    domain = parts[1]
                    if domain not in domains:
                        domains[domain] = {'requires': set(), 'allow_rules': set()}

                    domains[domain]['allow_rules'].add(line)

                    # Naively reconstruct the required types for this specific allow rule
                    target_type = parts[2].split(':')[0]
                    target_class = parts[2].split(':')[1] if ':' in parts[2] else parts[3]

                    domains[domain]['requires'].add(f"type {target_type};")
                    # Simplified class extraction for the YAML structure
                    permissions = re.search(r'\{ (.*?) \}', line)
                    if permissions:
                        domains[domain]['requires'].add(f"class {target_class} {{ {permissions.group(1)} }};")
                    else:
                        clean_perm = parts[3].strip(';')
                        domains[domain]['requires'].add(f"class {target_class} {clean_perm};")

    # Output formatted YAML
    for domain, data in domains.items():
        print(f"\n# --- Copy into ansible/roles/selinux_core/defaults/main/{domain.replace('kolla_', '').replace('_t', '')}.yml ---")
        print(f"  {domain.replace('kolla_', '').replace('_t', '')}_discovered:")
        print(f"    domain: \"{domain}\"")
        print(f"    requires:")
        for req in sorted(data['requires']):
            print(f"      - \"{req}\"")
        print(f"    allow_rules:")
        for rule in sorted(data['allow_rules']):
            print(f"      - \"{rule}\"")

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python3 selinux_audit2yaml.py <path_to_raw.te>")
        sys.exit(1)
    parse_te_file(sys.argv[1])
