#!/usr/bin/env python3
"""
Framework detection module.
Automatically detects the frontend framework used in a project.
"""

import os
import json


class FrameworkDetector:
    """Detects the frontend framework used in a project."""

    FRAMEWORK_SIGNALS = {
        'react': {
            'files': ['package.json'],
            'dependencies': ['react', 'react-dom', 'next', 'gatsby', 'remix'],
            'dev_dependencies': ['@vitejs/plugin-react', 'eslint-plugin-react', 'eslint-plugin-react-hooks'],
            'config_files': ['next.config.js', 'next.config.mjs', 'next.config.ts', 'gatsby-config.js'],
            'extensions': ['.jsx', '.tsx'],
        },
        'vue': {
            'files': ['package.json'],
            'dependencies': ['vue', 'nuxt', 'vuetify', 'element-plus', 'pinia', 'vuex'],
            'dev_dependencies': ['@vitejs/plugin-vue', 'eslint-plugin-vue', 'vue-loader'],
            'config_files': ['vue.config.js', 'nuxt.config.js', 'nuxt.config.ts', 'vite.config.ts'],
            'extensions': ['.vue'],
        },
        'svelte': {
            'files': ['package.json'],
            'dependencies': ['svelte', '@sveltejs/kit', '@sveltejs/vite-plugin-svelte'],
            'dev_dependencies': ['svelte-preprocess', '@sveltejs/adapter-auto', '@sveltejs/adapter-node'],
            'config_files': ['svelte.config.js', 'svelte.config.ts'],
            'extensions': ['.svelte'],
        },
    }

    @classmethod
    def detect(cls, project_path):
        """Detect the framework used in the project.

        Returns:
            str: Framework name ('react', 'vue', 'svelte', 'html', 'generic')
        """
        scores = {'react': 0, 'vue': 0, 'svelte': 0, 'html': 0}

        # Check package.json
        pkg_path = os.path.join(project_path, 'package.json')
        if os.path.exists(pkg_path):
            try:
                with open(pkg_path, 'r', encoding='utf-8', errors='ignore') as f:
                    pkg = json.load(f)

                deps = list(pkg.get('dependencies', {}).keys())
                dev_deps = list(pkg.get('devDependencies', {}).keys())
                all_deps = deps + dev_deps

                for fw, signals in cls.FRAMEWORK_SIGNALS.items():
                    for dep in signals.get('dependencies', []):
                        if dep in all_deps:
                            scores[fw] += 3
                    for dep in signals.get('dev_dependencies', []):
                        if dep in all_deps:
                            scores[fw] += 2
            except (json.JSONDecodeError, IOError):
                pass

        # Check config files
        for fw, signals in cls.FRAMEWORK_SIGNALS.items():
            for config in signals.get('config_files', []):
                if os.path.exists(os.path.join(project_path, config)):
                    scores[fw] += 4

        # Check file extensions
        for root, dirs, files in os.walk(project_path):
            # Skip common ignored directories
            dirs[:] = [d for d in dirs if d not in (
                'node_modules', '.git', 'dist', 'build', '.next',
                '.nuxt', '.output', '.svelte-kit', 'coverage', '.cache',
                '__pycache__', '.venv', 'venv', 'vendor', 'bower_components'
            )]

            for f in files:
                _, ext = os.path.splitext(f)
                for fw, signals in cls.FRAMEWORK_SIGNALS.items():
                    if ext in signals.get('extensions', []):
                        scores[fw] += 1

            # Only scan top 20 directories for performance
            if len(files) > 200:
                break

        # Check for HTML-only project
        html_files = 0
        js_files = 0
        for root, dirs, files in os.walk(project_path):
            dirs[:] = [d for d in dirs if d not in (
                'node_modules', '.git', 'dist', 'build', '.next',
                '.nuxt', '.output', '.svelte-kit', 'coverage', '.cache',
                '__pycache__', '.venv', 'venv', 'vendor', 'bower_components'
            )]
            for f in files:
                ext = os.path.splitext(f)[1].lower()
                if ext == '.html':
                    html_files += 1
                elif ext in ('.js', '.ts', '.jsx', '.tsx', '.vue', '.svelte'):
                    js_files += 1
            if html_files + js_files > 100:
                break

        if js_files == 0 and html_files > 0:
            scores['html'] += 5

        # Determine winner
        max_score = max(scores.values())
        if max_score == 0:
            return 'generic'

        for fw, score in scores.items():
            if score == max_score:
                return fw

        return 'generic'

    @classmethod
    def get_framework_files(cls, project_path, framework):
        """Get the list of relevant source files for the detected framework."""
        extensions_map = {
            'react': {'.js', '.jsx', '.ts', '.tsx', '.mjs', '.cjs'},
            'vue': {'.js', '.ts', '.vue', '.mjs', '.cjs'},
            'svelte': {'.js', '.ts', '.svelte', '.mjs', '.cjs'},
            'html': {'.html', '.htm'},
            'generic': {'.js', '.ts', '.jsx', '.tsx', '.mjs', '.cjs', '.html', '.htm'},
        }

        extensions = extensions_map.get(framework, extensions_map['generic'])
        source_files = []

        for root, dirs, files in os.walk(project_path):
            dirs[:] = [d for d in dirs if d not in (
                'node_modules', '.git', 'dist', 'build', '.next',
                '.nuxt', '.output', '.svelte-kit', 'coverage', '.cache',
                '.parcel-cache', '.turbo', '.vercel', '__pycache__',
                '.venv', 'venv', 'vendor', 'bower_components', '.env'
            )]

            for f in files:
                ext = os.path.splitext(f)[1].lower()
                if ext in extensions:
                    source_files.append(os.path.join(root, f))

        return source_files
