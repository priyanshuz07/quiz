#!/usr/bin/env python3
"""Run QuizMaster's Django management commands."""

import os
import sys

from django.core.management import execute_from_command_line


if __name__ == "__main__":
    os.environ["DJANGO_SETTINGS_MODULE"] = "quiz_config.settings"
    execute_from_command_line(sys.argv)
