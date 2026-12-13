import argparse
import importlib.util
import json
import os
import sys

import numpy as np


def load_original(seismic_dir):
    sys.dont_write_bytecode = True
    path = os.path.join(seismic_dir, "scripts", "convert_json_to_inner_format.py")
    spec = importlib.util.spec_from_file_location("seismic_convert", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Shards:

    def __init__(self, folder):
        names = sorted(filter(lambda x: x.endswith(".json"), os.listdir(folder)), key=lambda x: x.split(".", maxsplit=1))
        self.files = [os.path.join(folder, n) for n in names]
        self.ids = []
        for f in self.files:
            self.ids.extend(e["id"] for e in self._load(f))

    @staticmethod
    def _load(path):
        with open(path) as f:
            return json.load(f)["vectors"]

    def __len__(self):
        return len(self.ids)

    def __iter__(self):
        for f in self.files:
            for e in self._load(f):
                yield dict(zip(e["coordinates"], e["values"]))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--seismic-dir", required=True, help="raiz do repositório seismic (tag SIGIR)")
    p.add_argument("--document-path", required=True, help="pasta com os shards .json")
    p.add_argument("--query-path", required=True)
    p.add_argument("--output-dir", required=True)
    a = p.parse_args()

    orig = load_original(a.seismic_dir)
    data_dir = os.path.join(a.output_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    docs = Shards(a.document_path)
    orig.write_sparse_vectors_to_binary_file(os.path.join(data_dir, "documents.bin"), docs)
    queries, query_ids = orig.convert_queries_from_nq(a.query_path)
    orig.write_sparse_vectors_to_binary_file(os.path.join(data_dir, "queries.bin"), queries)
    np.save(os.path.join(data_dir, "doc_ids.npy"), docs.ids)
    np.save(os.path.join(data_dir, "queries_ids.npy"), query_ids)


if __name__ == "__main__":
    main()
