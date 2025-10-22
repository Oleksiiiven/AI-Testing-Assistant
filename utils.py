#!/usr/bin/env python3
"""
AI Testing Assistant - Utility Functions
Helper functions for reports, exports, and analysis
"""

import json
import csv
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional


class ReportExporter:
    """Export test reports in various formats"""

    @staticmethod
    def to_json(report: Dict[str, Any], output_path: str) -> str:
        """Export report to JSON"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        return output_path

    @staticmethod
    def to_csv(results: List[Dict], output_path: str) -> str:
        """Export test results to CSV"""
        if not results:
            raise ValueError("No results to export")

        fieldnames = list(results[0].keys())

        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)

        return output_path


class TestAnalyzer:
    """Analyze test results and provide insights"""

    @staticmethod
    def calculate_metrics(results: List[Dict]) -> Dict[str, Any]:
        """Calculate test metrics"""
        if not results:
            return {}

        total = len(results)
        passed = len([r for r in results if r.get('status') == 'passed'])
        failed = total - passed

        durations = [r.get('duration', 0) for r in results]
        avg_duration = sum(durations) / len(durations) if durations else 0

        return {
            'total_tests': total,
            'passed': passed,
            'failed': failed,
            'pass_rate': round((passed / total * 100), 2) if total > 0 else 0,
            'total_duration': sum(durations),
            'avg_duration': round(avg_duration, 2),
            'min_duration': min(durations) if durations else 0,
            'max_duration': max(durations) if durations else 0,
        }


def generate_test_report(results: List[Dict], output_dir: str = "./reports",
                         formats: List[str] = ['json']) -> Dict[str, str]:
    """Generate test reports in multiple formats"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    metrics = TestAnalyzer.calculate_metrics(results)
    report = {
        'summary': metrics,
        'detailed_results': results,
        'timestamp': datetime.now().isoformat()
    }

    exporter = ReportExporter()
    generated = {}

    if 'json' in formats:
        json_path = output_path / f"report_{timestamp}.json"
        generated['json'] = exporter.to_json(report, str(json_path))

    if 'csv' in formats:
        csv_path = output_path / f"results_{timestamp}.csv"
        generated['csv'] = exporter.to_csv(results, str(csv_path))

    return generated
