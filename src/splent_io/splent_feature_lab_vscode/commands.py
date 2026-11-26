"""
CLI commands contributed by splent_feature_lab_vscode.

These commands are auto-discovered by the framework and exposed in the
SPLENT CLI under the ``feature:lab_vscode`` group.

Usage::

    splent feature:lab_vscode hello
"""

import click


@click.command("hello")
def hello():
    """An example command. Replace it with your own."""
    click.echo("  Hello from splent_feature_lab_vscode!")


cli_commands = [hello]
