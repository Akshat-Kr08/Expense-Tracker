#!/usr/bin/env python

import os
import sys
import django
from datetime import datetime
from django.test.utils import get_runner
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'expense_config.settings')
django.setup()


class TestReportGenerator:
    """Generates a detailed test report"""
    
    def __init__(self):
        self.test_results = []
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0
        self.errors = []
        
    def extract_test_description(self, test_method):
        """Extract test description from docstring or method name"""
        if hasattr(test_method, '__doc__') and test_method.__doc__:
            docstring = test_method.__doc__.strip()
            # Return full docstring (e.g., "Test 1: Signup page loads successfully")
            return docstring
        else:
            # Convert method name to readable format
            name = test_method.__name__.replace('test_', '').replace('_', ' ').title()
            return name
    
    def get_test_class_name(self, test):
        """Get the test class name with description"""
        test_class = test.__class__.__name__
        # Get class docstring if available
        if hasattr(test.__class__, '__doc__') and test.__class__.__doc__:
            class_doc = test.__class__.__doc__.strip()
            return f"{test_class} - {class_doc}"
        return test_class
    
    def collect_test_info(self):
        """Collect information about all tests before running them"""
        from django.test.utils import get_runner
        from django.test import TestCase
        
        # Import test modules to discover tests
        import tracker.tests
        import accounts.tests
        
        test_info = []
        
        # Collect from tracker.tests
        for attr_name in dir(tracker.tests):
            attr = getattr(tracker.tests, attr_name)
            if (isinstance(attr, type) and 
                issubclass(attr, TestCase) and 
                attr != TestCase):
                
                class_doc = attr.__doc__.strip() if attr.__doc__ else ""
                class_name = f"{attr.__name__} - {class_doc}" if class_doc else attr.__name__
                
                # Get all test methods
                for method_name in dir(attr):
                    if method_name.startswith('test_'):
                        method = getattr(attr, method_name)
                        description = self.extract_test_description(method)
                        test_id = f"tracker.tests.{attr.__name__}.{method_name}"
                        
                        test_info.append({
                            'id': test_id,
                            'class': class_name,
                            'method': method_name,
                            'description': description,
                            'module': 'tracker.tests'
                        })
        
        # Collect from accounts.tests
        for attr_name in dir(accounts.tests):
            attr = getattr(accounts.tests, attr_name)
            if (isinstance(attr, type) and 
                issubclass(attr, TestCase) and 
                attr != TestCase):
                
                class_doc = attr.__doc__.strip() if attr.__doc__ else ""
                class_name = f"{attr.__name__} - {class_doc}" if class_doc else attr.__name__
                
                # Get all test methods
                for method_name in dir(attr):
                    if method_name.startswith('test_'):
                        method = getattr(attr, method_name)
                        description = self.extract_test_description(method)
                        test_id = f"accounts.tests.{attr.__name__}.{method_name}"
                        
                        test_info.append({
                            'id': test_id,
                            'class': class_name,
                            'method': method_name,
                            'description': description,
                            'module': 'accounts.tests'
                        })
        
        return test_info
    
    def run_tests(self):
        """Run all tests and collect results"""
        print("Running tests...")
        print("=" * 80)
        
        # Collect test information
        test_info = self.collect_test_info()
        
        # Setup test environment
        from django.test.utils import setup_test_environment, teardown_test_environment
        setup_test_environment()
        
        try:
            # Build test suite using Django's test runner
            TestRunner = get_runner(settings)
            test_runner = TestRunner(verbosity=1, interactive=False, keepdb=False)
            test_suite = test_runner.build_suite(['tracker', 'accounts'])
            
            # Use unittest's TextTestRunner to run tests and capture results
            from unittest import TextTestRunner
            from io import StringIO
            
            stream = StringIO()
            runner = TextTestRunner(stream=stream, verbosity=1)
            result = runner.run(test_suite)
            
            # Process results
            self.total_tests = result.testsRun
            self.failed_tests = len(result.failures) + len(result.errors)
            self.passed_tests = self.total_tests - self.failed_tests
            
            # Create a mapping of test IDs to results
            failure_map = {}
            for test, error_msg in result.failures:
                failure_map[test.id()] = ('FAILED', error_msg)
            
            for test, error_msg in result.errors:
                failure_map[test.id()] = ('ERROR', error_msg)
            
            # Match test info with results
            for info in test_info:
                test_id = info['id']
                if test_id in failure_map:
                    status, error_msg = failure_map[test_id]
                else:
                    status = 'PASSED'
                    error_msg = None
                
                self.test_results.append({
                    'class': info['class'],
                    'method': info['method'],
                    'description': info['description'],
                    'status': status,
                    'error': error_msg
                })
            
            # Store errors for summary
            self.errors = result.failures + result.errors
            
            return True
        finally:
            teardown_test_environment()
    
    def generate_report(self, output_file='test_report.txt'):
        """Generate the text report"""
        if not self.test_results:
            print("No test results to report.")
            return None
        
        report_lines = []
        
        # Header
        report_lines.append("=" * 80)
        report_lines.append("EXPENSE TRACKER - TEST REPORT")
        report_lines.append("=" * 80)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        
        # Summary
        report_lines.append("SUMMARY")
        report_lines.append("-" * 80)
        report_lines.append(f"Total Tests:    {self.total_tests}")
        report_lines.append(f"Passed:         {self.passed_tests} ({self.passed_tests/self.total_tests*100:.1f}%)")
        report_lines.append(f"Failed:          {self.failed_tests} ({self.failed_tests/self.total_tests*100:.1f}%)")
        report_lines.append("")
        
        # Group tests by class
        current_class = None
        for test in self.test_results:
            if test['class'] != current_class:
                if current_class is not None:
                    report_lines.append("")
                current_class = test['class']
                report_lines.append("=" * 80)
                report_lines.append(f"TEST CLASS: {current_class}")
                report_lines.append("=" * 80)
                report_lines.append("")
            
            # Test entry
            status_symbol = "✓" if test['status'] == "PASSED" else "✗"
            status_text = test['status']
            
            report_lines.append(f"{status_symbol} [{status_text}] {test['description']}")
            report_lines.append(f"   Method: {test['method']}")
            
            if test['error']:
                # Add error details (first few lines)
                error_lines = test['error'].split('\n')[:3]
                report_lines.append(f"   Error Details:")
                for line in error_lines:
                    if line.strip():
                        report_lines.append(f"      {line.strip()}")
            
            report_lines.append("")
        
        # Failed tests details
        if self.failed_tests > 0:
            report_lines.append("")
            report_lines.append("=" * 80)
            report_lines.append("FAILED TESTS DETAILS")
            report_lines.append("=" * 80)
            report_lines.append("")
            
            for test in self.test_results:
                if test['status'] != "PASSED" and test['error']:
                    report_lines.append(f"Test: {test['description']}")
                    report_lines.append(f"Class: {test['class']}")
                    report_lines.append(f"Method: {test['method']}")
                    report_lines.append("Error:")
                    # Limit error message length
                    error_msg = test['error']
                    if len(error_msg) > 1000:
                        error_msg = error_msg[:1000] + "\n... (truncated)"
                    report_lines.append(error_msg)
                    report_lines.append("-" * 80)
                    report_lines.append("")
        
        # Footer
        report_lines.append("=" * 80)
        report_lines.append("END OF REPORT")
        report_lines.append("=" * 80)
        
        # Write to file
        report_content = '\n'.join(report_lines)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        # Also print to console (without Unicode characters for Windows compatibility)
        try:
            console_content = report_content.replace('✓', '[PASS]').replace('✗', '[FAIL]')
            print("\n" + console_content)
        except UnicodeEncodeError:
            # Fallback if encoding still fails
            console_content = report_content.encode('ascii', 'replace').decode('ascii')
            console_content = console_content.replace('✓', '[PASS]').replace('✗', '[FAIL]')
            print("\n" + console_content)
        print(f"\nReport saved to: {output_file}")
        
        return output_file


def main():
    """Main function"""
    generator = TestReportGenerator()
    
    if generator.run_tests():
        output_file = generator.generate_report()
        if output_file:
            print(f"\n[SUCCESS] Test report generated successfully: {output_file}")
            
            # Return exit code based on test results
            if generator.failed_tests > 0:
                sys.exit(1)
            else:
                sys.exit(0)
        else:
            print("[FAIL] Failed to generate report")
            sys.exit(1)
    else:
        print("✗ Failed to run tests")
        sys.exit(1)


if __name__ == '__main__':
    main()
