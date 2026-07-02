#!/usr/bin/env python3
import argparse
from stm32_agent.rag_indexer import build_index


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--docs-dir', required=True)
    p.add_argument('--index-path', default='data/faiss.index')
    p.add_argument('--meta-path', default='data/meta.json')
    args = p.parse_args()
    build_index(args.docs_dir, index_path=args.index_path, meta_path=args.meta_path)

if __name__ == '__main__':
    main()
