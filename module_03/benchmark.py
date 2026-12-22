"""Сравнение параметров в изолированных локальных коллекциях Qdrant."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import corpus_loader
import ingestion as idx
import vector_store as vs


def measure(model, size, overlap, full=False):
    idx.CHUNK_SIZE, idx.OVERLAP = size, overlap
    print(f"\nРазмер {size}, нахлёст {overlap}")
    with TemporaryDirectory() as temp:
        idx.MANIFEST_PATH = Path(temp) / "manifest.json"
        client = idx.make_client(True, Path(temp) / "index")
        try:
            manifest, chunks = idx.build_index(client, model)
            alias = manifest["alias"]
            assert client.count(alias).count == len(chunks)
            if full:
                a, b = [c["id"] for c in chunks if c["payload"]["doc_id"] == "EXT-FNP-461"
                        and c["payload"]["page"] == 2][:2]
                points = {hit.id: hit.payload for hit in client.retrieve(alias, [a, b])}
                assert points[a]["text"][-overlap:] == points[b]["text"][:overlap]
                print("Поля точки:", sorted(points[a]))
                print("Общие символы:", overlap, "Пример:", repr(points[b]["text"][:50]))
                for kind in (None, "регламент"):
                    print("Фильтр:", kind)
                    for q in vs.QUERIES:
                        hits = vs.search(client, model, q, alias, doc_type=kind)
                        assert hits and all(kind is None or h.payload["type"] == kind for h in hits)
                        vs.show(hits, q)
                scores = [vs.search(client, model, q, alias)[0].score for q in vs.QUERIES]
                for cutoff in (0.3, 0.5):
                    print(f"Порог {cutoff}: ниже порога {sum(x < cutoff for x in scores)} из {len(scores)}")
            vs.check_questions(client, model, alias)
            if full:
                vs.baseline_whole_documents(model)
                vs.threshold_report(client, model, alias)
        finally:
            client.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("corpus", type=Path, help="Папка с JSON-документами")
    args = parser.parse_args()
    corpus_loader.CORPUS_DIR = args.corpus.resolve(strict=True)
    model = idx.SentenceTransformer(idx.MODEL_NAME)
    for size, overlap in [(600, 150), (400, 0), (400, 100)]:
        measure(model, size, overlap, full=(size == 600))
