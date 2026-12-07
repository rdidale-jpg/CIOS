"""Launch the first Mundara journey in a disposable loopback Flora instance."""
import argparse
import os
from tempfile import TemporaryDirectory

from ..mundara_investment import revision_snapshot
from ..research_intelligence.source_lifecycle import lifecycle_path
from ..storage import atomic_write_json
from .app import FloraWebHandler, run


class MundaraReviewHandler(FloraWebHandler):
    mundara_review = True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    with TemporaryDirectory(prefix='flora-mundara-') as workspace:
        os.environ['FLORA_DATA_DIR'] = workspace
        atomic_write_json(lifecycle_path(), revision_snapshot())
        print(f'Review the journey at http://127.0.0.1:{args.port}/mundara/uk', flush=True)
        run('127.0.0.1', args.port, handler=MundaraReviewHandler)


if __name__ == '__main__':
    main()
