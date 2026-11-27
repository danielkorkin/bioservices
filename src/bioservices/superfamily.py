#  This file is part of bioservices software
#
#  Copyright (c) The SUPERFAMILY authors and Julian Gough 2001-2026
#
#  Distributed under the GPLv3 License.
#  See accompanying file LICENSE.txt or copy at
#      http://www.gnu.org/licenses/gpl-3.0.html
#
#  website: https://github.com/cokelaer/bioservices
#  documentation: http://packages.python.org/bioservices
#
##############################################################################
"""Interface to the SUPERFAMILY 2 web service

.. topic:: What is SUPERFAMILY?

    :URL: https://supfam.org

    .. highlights::

        SUPERFAMILY is a database of structural and functional protein
        annotations, based on SCOP domain assignments using hidden Markov
        models, for completely sequenced genomes.

        -- From the SUPERFAMILY web site


"""

import time

import pandas as pd

from bioservices import logger
from bioservices.services import REST

logger.name = __name__

__all__ = ["Superfamily"]


class Superfamily:
    """Interface to the SUPERFAMILY 2 service

    Retrieve the genome hierarchy, the domain assignments of a known protein,
    or run a sequence search on a FASTA sequence::

        from bioservices import Superfamily
        s = Superfamily()
        s.get_hierarchy()
        df = s.sequence_search(">seq1\nMKTAYIAKQRQISFVKSHFSRQ")

    """

    _base_url = "https://supfam.org"

    def __init__(self, verbose=False, cache=False):
        """**Constructor**

        :param bool verbose: prints informative messages (default is off)
        :param bool cache: use cache (default is off)
        """
        self.services = REST(name="Superfamily", url=Superfamily._base_url, verbose=verbose, cache=cache)
        self.logger = self.services.logging

    def _health(self):
        """Check that the service answers; raise TimeoutError otherwise."""
        try:
            return self.services.http_get("", timeout=20)
        except Exception as e:
            raise TimeoutError("Health check timed out or failed") from e

    def get_hierarchy(self):
        """Return the genome hierarchy (taxonomy tree) as a dictionary."""
        return self.services.http_get("genome/hierarchy.json", frmt="json")

    def get_protein_sequence_domains(self, genome: str, sequence_id: str):
        """Return the domain assignments of a protein as a dictionary.

        :param str genome: genome code (e.g. ``hs`` for human)
        :param str sequence_id: protein identifier within that genome
        """
        return self.services.http_get(f"genome/{genome}/sequence/{sequence_id}.json")

    def _start_sequence_search(self, fasta: str) -> str:
        """Submit a FASTA sequence and return the run ID it is redirected to."""
        self.services.http_post(
            "sequence/search",
            files={"sequence_text": (None, fasta)},
            timeout=self.services.TIMEOUT,
        )
        res = self.services.last_response
        if res is None or res.request.method != "POST" or not res.history:
            raise RuntimeError("SUPERFAMILY sequence search did not redirect to a run ID")
        runid = res.url.rstrip("/").rsplit("/", 1)[1]
        self.logger.info(f"Search submitted, run ID: {runid}")
        return runid

    def _wait_for_results(self, runid: str, poll=15, max_wait=1800):
        """Poll a run until complete; raise TimeoutError after ``max_wait`` s."""
        waited = 0
        while True:
            status = self.services.http_get(f"sequence/results/{runid}", frmt="json")
            if isinstance(status, dict) and status.get("complete"):
                self.logger.info(f"Run {runid} complete after {waited}s")
                return
            if waited >= max_wait:
                raise TimeoutError(f"run {runid} not complete after {max_wait}s")
            self.logger.info(f"Run {runid} not ready yet, waited {waited}s")
            time.sleep(poll)
            waited += poll

    def sequence_search(self, fasta: str) -> pd.DataFrame:
        """Search SUPERFAMILY domains in a sequence and wait for the result.

        :param str fasta: sequence(s) in FASTA format
        :return: dataframe with one row per domain assignment (columns: seqid,
            model, region, sf_evalue, model_start, alignment, fa_evalue, px, fa)
        """
        runid = self._start_sequence_search(fasta)
        self._wait_for_results(runid)
        tsv = self.services.http_get(f"sequence/download/{runid}", frmt="txt")

        cols = [
            "seqid",
            "model",
            "region",
            "sf_evalue",
            "model_start",
            "alignment",
            "fa_evalue",
            "px",
            "fa",
        ]
        rows = [line.split("\t") for line in tsv.splitlines() if line and not line.startswith("#")]
        return pd.DataFrame(rows, columns=cols)
