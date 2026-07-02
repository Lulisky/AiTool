#!/usr/bin/env python3
"""CLI entrypoint for AiTool agent-core commands"""
import os
import click
from dotenv import load_dotenv

load_dotenv()

from .openai_client import OpenAIClient
from .retriever import Retriever
from .knowledge_ingest import ingest_docs
from .code_analyzer import analyze_path
from .code_generator import propose_patches
from .static_checks import run_checks

@click.group()
def cli():
    """AiTool agent CLI"""
    pass

@cli.command()
@click.option("--docs-dir", required=True, help="Directory with docs to index")
@click.option("--index-path", default="data/faiss.index")
@click.option("--meta-path", default="data/meta.json")
def index_docs(docs_dir, index_path, meta_path):
    """Index docs into embeddings/FAISS"""
    ingest_docs(docs_dir, index_path=index_path, meta_path=meta_path)
    click.echo("Indexing finished")

@cli.command()
@click.option("--path", required=True, help="Path to source repo to analyze")
def analyze(path):
    """Analyze codebase and output module profile"""
    profile = analyze_path(path)
    click.echo(profile)

@cli.command()
@click.option("--issue", required=True, help="Natural language issue/task description")
@click.option("--index-path", default="data/faiss.index")
@click.option("--meta-path", default="data/meta.json")
def propose(issue, index_path, meta_path):
    """Propose patches for an issue: retrieves context and asks LLM to generate patches"""
    client = OpenAIClient()
    retr = Retriever(index_path, meta_path, client)
    context = retr.get_topk(issue, top_k=4)
    patches = propose_patches(issue, context, client)
    click.echo("Generated patches saved to patches/ (if any)")
    for p in patches:
        click.echo(f"- {p}")

@cli.command()
@click.option("--patch-file", required=True, type=click.Path(exists=True))
@click.option("--confirm/--no-confirm", default=False)
def apply_patch(patch_file, confirm):
    """Apply a generated patch to the repo (requires confirmation)"""
    click.echo("Applying patches is disabled in this demo. Inspect the patch and apply manually or run with --confirm")
    if confirm:
        click.echo("--confirm provided but automated apply is not implemented in this MVP.")

@cli.command()
@click.option("--path", required=True, help="Path or files to run static checks on")
def checks(path):
    res = run_checks(path)
    click.echo(res)

if __name__ == '__main__':
    cli()
