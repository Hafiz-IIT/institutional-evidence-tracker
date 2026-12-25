import unittest

from evidence_packet import build_packet, verify_packet, canonical_packet_bytes
from institutional_evidence_tracker import Evidence, InstitutionalCase


class EvidencePacketTests(unittest.TestCase):
    def test_packet_hash_is_deterministic(self):
        case = InstitutionalCase("C", decision_owner="office", required_evidence_ids={"E1"})
        case.add_evidence(Evidence("E1", "record", "official", submitted_by="submitter"))
        a = build_packet(case)
        b = build_packet(case)
        self.assertEqual(a["sha256"], b["sha256"])

    def test_verification_changes_packet_hash(self):
        case = InstitutionalCase("C", decision_owner="office", required_evidence_ids={"E1"},
                                 authorized_verifiers={"records-verifier"})
        case.add_evidence(Evidence("E1", "record", "official", submitted_by="submitter"))
        before = build_packet(case)["sha256"]
        case.verify_evidence("E1", verifier="records-verifier")
        after = build_packet(case)["sha256"]
        self.assertNotEqual(before, after)

    def test_packet_digest_detects_tampering(self):
        case = InstitutionalCase("C", decision_owner="office", required_evidence_ids={"E1"})
        case.add_evidence(Evidence("E1", "record", "official", submitted_by="submitter"))
        packet = build_packet(case)
        self.assertTrue(verify_packet(packet))
        packet["status"] = "approved"
        self.assertFalse(verify_packet(packet))

    def test_canonical_bytes_are_stable_and_utf8(self):
        case = InstitutionalCase("C", decision_owner="कार्यालय", required_evidence_ids={"E1"})
        case.add_evidence(Evidence("E1", "रिकॉर्ड", "official", submitted_by="submitter"))
        packet = build_packet(case)
        self.assertIn("कार्यालय".encode("utf-8"), canonical_packet_bytes(packet))


if __name__ == "__main__":
    unittest.main()
