#!/usr/bin/env python3
"""
JSON formatter - outputs scan results in JSON format.
"""

import json


class JsonFormatter:
    """Formats scan results as JSON."""

    @classmethod
    def format(cls, result, stream):
        """Format and write scan results as JSON."""
        data = result.to_dict()
        json.dump(data, stream, indent=2, ensure_ascii=False, default=str)
        stream.write('\n')
