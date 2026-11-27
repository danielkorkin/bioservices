#
#  This file is part of bioservices software
#
#  Copyright (c) 2013-2026 - EBI-EMBL
#
#
#  Distributed under the GPLv3 License.
#  See accompanying file LICENSE.txt or copy at
#      http://www.gnu.org/licenses/gpl-3.0.html
#
#  website: https://github.com/cokelaer/bioservices
#  documentation: http://bioservices.readthedocs.io
#
##############################################################################
"""Interface to the CATH protein structure classification

.. topic:: What is CATH?

    :URL: https://www.cathdb.info
    :REST: https://www.cathdb.info/version/v4_3_0/api/rest

    .. highlights::

        "CATH is a hierarchical classification of protein domain structures
        (Class, Architecture, Topology, Homologous superfamily), with
        functional families (FunFams) for each superfamily."

        -- CATH web site
"""

from __future__ import annotations

from bioservices.services import REST

__all__ = ["CATH"]

_IMAGE_SIZES = ("S", "M", "L")


class CATH:
    """Interface to the `CATH <https://www.cathdb.info>`_ REST API.

    Example::

        >>> from bioservices import CATH
        >>> cath = CATH()
        >>> cath.get_superfamily("1.10.8.10")["data"]["example_domain_id"]
        '1oaiA00'

    """

    _base_url = "https://www.cathdb.info"

    def __init__(self, version: str = "v4_3_0", verbose=False, cache=False):
        """.. rubric:: Constructor

        :param str version: CATH release (e.g. ``v4_3_0``)
        :param bool verbose: print informative messages
        :param bool cache: use HTTP cache
        """
        self.version = version
        self.services = REST(
            name="CATH",
            url=f"{CATH._base_url}/version/{version}/api/rest",
            cache=cache,
            verbose=verbose,
        )
        # file downloads are served outside the /api/rest prefix
        self._files = REST(
            name="CATH",
            url=f"{CATH._base_url}/version/{version}",
            cache=cache,
            verbose=verbose,
        )

    def _get_text(self, query: str, rest=None):
        """Return a plain-text resource, decoded when the server sent bytes."""
        res = (rest or self.services).http_get(query, frmt="txt")
        return res.decode() if isinstance(res, bytes) else res

    def get_superfamilies(self):
        """List all CATH superfamilies.

        :return: dict with the superfamilies under the ``data`` key.
        """
        return self.services.http_get("superfamily")

    def get_superfamily(self, sfam_id: str):
        """Get information about a CATH superfamily.

        :param str sfam_id: superfamily identifier (e.g. ``1.10.8.10``)
        :return: dict describing the superfamily and its domains.
        """
        return self.services.http_get(f"superfamily/{sfam_id}")

    def get_domain_summary(self, domain_id: str):
        """Get a summary of a CATH domain.

        :param str domain_id: CATH domain identifier (e.g. ``1cukA01``)
        :return: dict with the domain annotations (GO terms, EC, ...).
        """
        return self.services.http_get(f"domain_summary/{domain_id}")

    def get_domain_pdb(self, domain_id: str) -> str:
        """Get the PDB file of a CATH domain.

        :param str domain_id: CATH domain identifier (e.g. ``1cukA01``)
        :return: the structure in PDB format.
        """
        return self._get_text(f"id/{domain_id}.pdb")

    def get_domain_image(self, domain_id: str, size: str = "M") -> bytes:
        """Get a static PNG image of a CATH domain.

        :param str domain_id: CATH domain identifier (e.g. ``1cukA01``)
        :param str size: image size, one of ``S``, ``M`` or ``L``
        :return: the PNG image as bytes.
        :raises ValueError: if *size* is not ``S``, ``M`` or ``L``
        """
        if size not in _IMAGE_SIZES:
            raise ValueError(f"size must be one of {_IMAGE_SIZES}")
        return self.services.http_get(f"id/{domain_id}.png", frmt="png", params={"size": size})

    def get_funfams(self, sfam_id: str):
        """List all functional families (FunFams) of a superfamily.

        :param str sfam_id: superfamily identifier (e.g. ``1.10.8.10``)
        :return: dict with the FunFams under the ``data`` key.
        """
        return self.services.http_get(f"superfamily/{sfam_id}/funfam")

    def get_funfam(self, sfam_id: str, funfam_number: int):
        """Get information about a FunFam.

        :param str sfam_id: superfamily identifier (e.g. ``1.10.8.10``)
        :param int funfam_number: FunFam number within the superfamily
        :return: dict describing the FunFam.
        """
        return self.services.http_get(f"superfamily/{sfam_id}/funfam/{funfam_number}")

    def get_funfam_alignment(self, sfam_id: str, funfam_number: int) -> str:
        """Get the alignment of a FunFam in STOCKHOLM format.

        :param str sfam_id: superfamily identifier (e.g. ``1.10.8.10``)
        :param int funfam_number: FunFam number within the superfamily
        :return: the alignment as STOCKHOLM text.
        """
        return self._get_text(f"superfamily/{sfam_id}/funfam/{funfam_number}/files/stockholm", rest=self._files)

    def uniprot_to_funfam(self, uniprot_acc: str):
        """Get the FunFams matching a UniProtKB accession.

        :param str uniprot_acc: UniProtKB accession (e.g. ``P00520``)
        :return: dict with the matches under the ``data`` key.
        """
        return self.services.http_get(f"uniprot_to_funfam/{uniprot_acc}")

    def get_tree(self, node_id: str, depth: int):
        """List the children of a node of the CATH hierarchy.

        The hierarchy has 9 levels: C, A, T, H, S, O, L, I, D.

        :param str node_id: CATH node (e.g. ``1.10.8.10``)
        :param int depth: level down to which children are listed (1-9)
        :return: dict describing the node and its descendants.
        """
        return self.services.http_get(f"cathtree/from_cath_id_to_depth/{node_id}/{depth}")

    def get_ec(self, sfam_id: str):
        """List the unique EC terms of the PDB structures in a superfamily.

        :param str sfam_id: superfamily identifier (e.g. ``1.10.8.10``)
        :return: dict with the EC terms under the ``data`` key.
        """
        return self.services.http_get(f"superfamily/{sfam_id}/ec")
