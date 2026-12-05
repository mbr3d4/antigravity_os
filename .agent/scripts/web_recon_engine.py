#!/usr/bin/env python3
"""
web_recon_engine.py - Antigravity OS Web Reverse Engineering & Scaffolding Engine
----------------------------------------------------------------------------------
Orchestrated by Daedalus & Hephaestus:
1. Dissects HAR dumps into clean OpenAPI 3.0 specs.
2. Extracts Design Tokens and component hierarchies from Web artifacts.
3. Scaffolds complete DDD Angular 21 modules tailored for web-portal-ui.
"""

import argparse
import json
import os
import re
import sys
import yaml

def parse_har_to_contracts(har_file_path, output_path=None):
    """Parses a HAR file and extracts OpenAPI 3.0 endpoints and data schemas."""
    if not os.path.exists(har_file_path):
        print(f"Error: HAR file not found: {har_file_path}")
        return False

    with open(har_file_path, 'r', encoding='utf-8') as f:
        har_data = json.load(f)

    entries = har_data.get('log', {}).get('entries', [])
    print(f"Loaded {len(entries)} entries from HAR dump.")

    endpoints = {}

    for entry in entries:
        req = entry.get('request', {})
        res = entry.get('response', {})

        url = req.get('url', '')
        method = req.get('method', 'GET').upper()
        status = res.get('status', 200)

        # Filter out static assets
        if re.search(r'\.(js|css|png|jpg|jpeg|svg|woff2|ico|gif)(\?.*)?$', url, re.IGNORECASE):
            continue

        parsed_url = re.sub(r'https?://[^/]+', '', url)
        # Normalize IDs in path
        normalized_path = re.sub(r'/[0-9a-fA-F-]{16,36}(?=/|$)', '/{id}', parsed_url)
        normalized_path = re.sub(r'/\d+(?=/|$)', '/{id}', normalized_path)

        if normalized_path not in endpoints:
            endpoints[normalized_path] = {}

        if method not in endpoints[normalized_path]:
            endpoints[normalized_path][method] = {
                'summary': f"{method} {normalized_path}",
                'responses': {
                    str(status): {
                        'description': f"Response status {status}",
                        'content': {'application/json': {'schema': {}}}
                    }
                }
            }

            # Extract request body schema if present
            post_data = req.get('postData', {})
            if post_data and post_data.get('text'):
                try:
                    body_json = json.loads(post_data.get('text'))
                    endpoints[normalized_path][method]['requestBody'] = {
                        'content': {
                            'application/json': {
                                'schema': infer_json_schema(body_json)
                            }
                        }
                    }
                except:
                    pass

            # Extract response body schema if present
            res_content = res.get('content', {})
            if res_content and res_content.get('text'):
                try:
                    res_json = json.loads(res_content.get('text'))
                    endpoints[normalized_path][method]['responses'][str(status)]['content']['application/json']['schema'] = infer_json_schema(res_json)
                except:
                    pass

    openapi_doc = {
        'openapi': '3.0.0',
        'info': {
            'title': 'Reverse Engineered API Specification',
            'version': '1.0.0',
            'description': 'Extracted cleanly by Daedalus (Antigravity OS Web Recon Engine)'
        },
        'paths': endpoints
    }

    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            yaml.dump(openapi_doc, f, sort_keys=False)
        print(f"✅ Generated OpenAPI spec at {output_path} ({len(endpoints)} unique paths mapped).")
    else:
        print(yaml.dump(openapi_doc, sort_keys=False))

    return True

def infer_json_schema(obj):
    """Infers lightweight JSON schema from Python object."""
    if isinstance(obj, dict):
        props = {}
        for k, v in obj.items():
            props[k] = infer_json_schema(v)
        return {'type': 'object', 'properties': props}
    elif isinstance(obj, list):
        items = infer_json_schema(obj[0]) if obj else {'type': 'string'}
        return {'type': 'array', 'items': items}
    elif isinstance(obj, bool):
        return {'type': 'boolean'}
    elif isinstance(obj, int):
        return {'type': 'integer'}
    elif isinstance(obj, float):
        return {'type': 'number'}
    else:
        return {'type': 'string'}

def scaffold_portal_module(module_name, target_dir):
    """Scaffolds a DDD-compliant Angular 21 module matching web-portal-ui standards."""
    pascal_name = ''.join(w.capitalize() for w in module_name.replace('-', ' ').split())
    camel_name = pascal_name[0].lower() + pascal_name[1:]

    base_path = os.path.join(target_dir, module_name)
    dirs = [
        os.path.join(base_path, 'domain', 'contracts'),
        os.path.join(base_path, 'domain', 'repositories'),
        os.path.join(base_path, 'domain', 'use-cases'),
        os.path.join(base_path, 'domain', 'utils'),
        os.path.join(base_path, 'components'),
        os.path.join(base_path, 'navigation')
    ]

    for d in dirs:
        os.makedirs(d, exist_ok=True)

    # 1. Entity Contract
    entity_code = f"""export interface {pascal_name} {{
  id: string;
  name: string;
  status: {pascal_name}Status;
  createdAt: string;
  updatedAt?: string;
}}

export enum {pascal_name}Status {{
  OPERATIONAL = 'OPERATIONAL',
  DEGRADED = 'DEGRADED',
  PARTIAL_OUTAGE = 'PARTIAL_OUTAGE',
  MAJOR_OUTAGE = 'MAJOR_OUTAGE',
  MAINTENANCE = 'MAINTENANCE'
}}
"""
    with open(os.path.join(base_path, 'domain', 'contracts', f"{module_name}.entity.ts"), 'w') as f:
        f.write(entity_code)

    # 2. DTO Contract
    dto_code = f"""export interface {pascal_name}ResponseDto {{
  id: string;
  name: string;
  status: string;
  created_at: string;
  updated_at?: string;
}}

export interface Create{pascal_name}RequestDto {{
  name: string;
  status?: string;
}}
"""
    with open(os.path.join(base_path, 'domain', 'contracts', f"{module_name}.dto.ts"), 'w') as f:
        f.write(dto_code)

    # 3. Mapper Util
    mapper_code = f"""import {{ {pascal_name}, {pascal_name}Status }} from '../contracts/{module_name}.entity';
import {{ {pascal_name}ResponseDto }} from '../contracts/{module_name}.dto';

export function mapDtoTo{pascal_name}(dto: {pascal_name}ResponseDto): {pascal_name} {{
  return {{
    id: dto.id,
    name: dto.name,
    status: (dto.status as {pascal_name}Status) || {pascal_name}Status.OPERATIONAL,
    createdAt: dto.created_at,
    updatedAt: dto.updated_at
  }};
}}
"""
    with open(os.path.join(base_path, 'domain', 'utils', f"{module_name}.mapper.util.ts"), 'w') as f:
        f.write(mapper_code)

    # 4. Repository
    repo_code = f"""import {{ inject, Injectable }} from '@angular/core';
import {{ environment }} from '@environments/environment';
import {{ ManagementHttpBaseService }} from '@management/shared/services/management-http-base.service';
import {{ Observable }} from 'rxjs';
import {{ map }} from 'rxjs/operators';
import {{ {pascal_name} }} from '../contracts/{module_name}.entity';
import {{ {pascal_name}ResponseDto, Create{pascal_name}RequestDto }} from '../contracts/{module_name}.dto';
import {{ mapDtoTo{pascal_name} }} from '../utils/{module_name}.mapper.util';

@Injectable({{ providedIn: 'root' }})
export class {pascal_name}Repository extends ManagementHttpBaseService {{
  private readonly uri = `${{environment.apiManagement}}/{module_name}`;

  getAll(): Observable<{pascal_name}[]> {{
    return this.http.get<{pascal_name}ResponseDto[]>(this.uri).pipe(
      map(items => items.map(mapDtoTo{pascal_name}))
    );
  }}

  create(request: Create{pascal_name}RequestDto): Observable<{pascal_name}> {{
    return this.http.post<{pascal_name}ResponseDto>(this.uri, request).pipe(
      map(mapDtoTo{pascal_name})
    );
  }}
}}
"""
    with open(os.path.join(base_path, 'domain', 'repositories', f"{module_name}.repository.ts"), 'w') as f:
        f.write(repo_code)

    # 4b. Use Case (Strict DDD: UI never calls Repositories directly)
    use_case_code = f"""import {{ inject, Injectable }} from '@angular/core';
import {{ Observable }} from 'rxjs';
import {{ map }} from 'rxjs/operators';
import {{ UseCase }} from '@management/shared/domain/utils/types/use-case.util';
import {{ {pascal_name} }} from '../contracts/{module_name}.entity';
import {{ {pascal_name}Repository }} from '../repositories/{module_name}.repository';

export type Get{pascal_name}sInput = void;

export interface Get{pascal_name}sOutput {{
  items: {pascal_name}[];
}}

@Injectable({{ providedIn: 'root' }})
export class Get{pascal_name}sUseCase
  implements UseCase<Get{pascal_name}sInput, Observable<Get{pascal_name}sOutput>>
{{
  private readonly repository = inject({pascal_name}Repository);

  execute(): Observable<Get{pascal_name}sOutput> {{
    return this.repository.getAll().pipe(
      map((items) => ({{ items }})),
    );
  }}
}}
"""
    with open(os.path.join(base_path, 'domain', 'use-cases', f"get-{module_name}s.use-case.ts"), 'w') as f:
        f.write(use_case_code)

    # 5. Paths & Routes
    paths_code = f"""export const {camel_name}Paths = {{
  root: '{module_name}',
  details: '{module_name}/:id'
}};
"""
    with open(os.path.join(base_path, 'navigation', 'paths.ts'), 'w') as f:
        f.write(paths_code)

    routes_code = f"""import {{ Routes }} from '@angular/router';
import {{ AuthGuard }} from '@lab-apps-components/auth';
import {{ PermissionGuard }} from '@shared/guards/permission.guard';
import {{ TapRole }} from '@management/shared/roles/management.roles';
import {{ {camel_name}Paths }} from './paths';
import {{ {pascal_name}Component }} from '../{module_name}.component';

export const {camel_name}Routes: Routes = [
  {{
    path: {camel_name}Paths.root,
    component: {pascal_name}Component,
    canActivate: [AuthGuard, PermissionGuard],
    data: {{
      roles: [TapRole.ADM],
      resource: '{module_name}'
    }}
  }}
];
"""
    with open(os.path.join(base_path, 'navigation', 'routes.ts'), 'w') as f:
        f.write(routes_code)

    # 6. Component Entrypoint (Consumes UseCase)
    comp_code = f"""import {{ Component, OnInit, inject }} from '@angular/core';
import {{ CommonModule }} from '@angular/common';
import {{ PoModule }} from '@po-ui/ng-components';
import {{ Get{pascal_name}sUseCase }} from './domain/use-cases/get-{module_name}s.use-case';
import {{ {pascal_name} }} from './domain/contracts/{module_name}.entity';

@Component({{
  selector: 'app-{module_name}',
  standalone: true,
  imports: [CommonModule, PoModule],
  template: `
    <po-page-default p-title="{pascal_name}">
      <po-table [p-items]="items"></po-table>
    </po-page-default>
  `,
  styles: []
}})
export class {pascal_name}Component implements OnInit {{
  private readonly get{pascal_name}sUseCase = inject(Get{pascal_name}sUseCase);
  items: {pascal_name}[] = [];

  ngOnInit(): void {{
    this.get{pascal_name}sUseCase.execute().subscribe(res => this.items = res.items);
  }}
}}
"""
    with open(os.path.join(base_path, f"{module_name}.component.ts"), 'w') as f:
        f.write(comp_code)

    print(f"✅ Successfully scaffolded DDD module '{module_name}' in {base_path} (Ready for Hephaestus).")
    return True

def main():
    parser = argparse.ArgumentParser(description="Antigravity OS Web Recon Engine")
    parser.add_argument('--har', help="Path to input .har file to parse")
    parser.add_argument('--output', help="Output path for OpenAPI/contracts")
    parser.add_argument('--scaffold-portal', help="Scaffold a DDD Angular 21 module (specify module name)")
    parser.add_argument('--target-dir', default="scratch_space/scaffolded_modules", help="Target dir for scaffolded module")

    args = parser.parse_args()

    if args.har:
        parse_har_to_contracts(args.har, args.output)
    elif args.scaffold_portal:
        scaffold_portal_module(args.scaffold_portal, args.target_dir)
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
