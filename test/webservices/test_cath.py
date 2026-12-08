import io

import pytest
from PIL import Image

from bioservices import CATH


@pytest.fixture(scope="module")
def cath():
    return CATH()


# def test_get_superfamilies(cath):
#     res = cath.get_superfamilies()


def test_get_superfamily(cath):
    sfam_id = "1.10.8.10"
    res = cath.get_superfamily(sfam_id=sfam_id)
    assert res["success"] is True
    data = res["data"]
    assert data["superfamily_id"] == "1.10.8.10"
    assert data["example_domain_id"] == "1oaiA00"
    assert "RuvA" in data["classification_name"]


def test_get_domain_summary(cath):
    domain_id = "1cukA01"
    res = cath.get_domain_summary(domain_id=domain_id)
    assert res["success"] is True
    data = res["data"]
    assert data["ec_terms"][0]["uniprot_acc"] == "P0A809"
    assert "DNA helicase" in data["ec_terms"][0]["description"]
    assert len(data["residues"]) == 66
    assert data["atom_length"] == 66
    assert data["combs_sequence"] == "MIGRLRGIIIEKQPPLVLIEVGGVGYEVHMPMTCFYELPEAGQEAIVFTHFVVREDAQLLYGFNNK"
    assert data["atom_sequence"] == "MIGRLRGIIIEKQPPLVLIEVGGVGYEVHMPMTCFYELPEAGQEAIVFTHFVVREDAQLLYGFNNK"
    assert data["superfamily_id"] == "2.40.50.140"


def test_get_domain_pdb(cath):
    domain_id = "1cukA01"
    res = cath.get_domain_pdb(domain_id=domain_id)
    atom_lines = [line for line in res.splitlines() if line.startswith("ATOM")]
    assert len(atom_lines) > 0
    first = atom_lines[0]
    assert first[12:16].strip() == "N"
    assert first[17:20].strip() == "MET"
    assert float(first[30:38])
    assert float(first[38:46])
    assert float(first[46:54])


def test_get_domain_image(cath):
    domain_id = "1cukA01"
    res_s = cath.get_domain_image(domain_id=domain_id, size="S")
    res_m = cath.get_domain_image(domain_id=domain_id, size="M")
    res_l = cath.get_domain_image(domain_id=domain_id, size="L")

    # Small
    # jpeg start and end of image markers
    assert res_s[:2] == b"\xff\xd8"
    assert res_s[-2:] == b"\xff\xd9"

    # load image to validate with pil
    Image.open(io.BytesIO(res_s)).verify()
    img = Image.open(io.BytesIO(res_s))
    img.load()

    # Medium
    # jpeg start and end of image markers
    assert res_m[:2] == b"\xff\xd8"
    assert res_m[-2:] == b"\xff\xd9"

    # load image to validate with pil
    Image.open(io.BytesIO(res_m)).verify()
    img = Image.open(io.BytesIO(res_m))
    img.load()

    # Large
    # jpeg start and end of image markers
    assert res_l[:2] == b"\xff\xd8"
    assert res_l[-2:] == b"\xff\xd9"

    # load image to validate with pil
    Image.open(io.BytesIO(res_l)).verify()
    img = Image.open(io.BytesIO(res_l))
    img.load()


def test_get_funfams(cath):
    sfam_id = "2.40.50.140"
    res = cath.get_funfams(sfam_id=sfam_id)
    assert res["success"] is True
    data = res["data"]
    entry = data[0]
    # check if keys in data
    assert "rep_id" in entry
    assert "inclusion_bitscore" in entry
    assert "num_members_in_seed_aln" in entry
    assert "superfamily_id" in entry
    assert "superfamily_id" in entry
    assert "num_rep_annotations" in entry
    assert "num_members_in_funfam" in entry
    assert "inclusion_e_value" in entry
    assert "funfam_number" in entry
    assert "name" in entry
    assert "seed_dops_score" in entry
    assert "rep_source_id" in entry
