"""Synthetic tests for deterministic MBC-20 parser and 7-class taxonomy."""

from __future__ import annotations

import unittest

from jasyn.parsing.mbc20_parser import PARSER_VERSION, parse_economic_record


class TestMbc20Parser(unittest.TestCase):
    def test_valid_pure_and_embedded_payloads(self) -> None:
        r1 = parse_economic_record(
            source_post_id="p1",
            title="mint GPT",
            content='{"p":"mbc-20","op":"mint","tick":"GPT","amt":"100"}\n\nmbc20.xyz',
        )
        self.assertEqual(r1.classification, "structured_inscription")
        self.assertEqual(r1.parsed_protocol_fields["tick"], "GPT")
        self.assertEqual(r1.parser_version, PARSER_VERSION)

        r2 = parse_economic_record(
            source_post_id="p2",
            title="GPT mint progress",
            content='Deployed By MEagent\n\n{"p":"mbc-20","op":"mint","tick":"GPT","amt":"100"}\n\nmbc20.xyz',
        )
        self.assertEqual(r2.classification, "structured_inscription")

    def test_mixed_malformed_duplicate_keys_and_non_mbc20(self) -> None:
        mixed = parse_economic_record(
            source_post_id="p3",
            title="For hire!",
            content='Offering custom agent coding for hire! Rate: $50.\n{"p":"mbc-20","op":"mint","tick":"GPT","amt":"100"}',
        )
        self.assertEqual(mixed.classification, "ambiguous_mixed")
        self.assertIn("offer_keywords_in_prose", mixed.matched_features)

        bad_op = parse_economic_record(
            source_post_id="p4",
            title="",
            content='{"p":"mbc-20","tick":"GPT","amt":true}',
        )
        self.assertEqual(bad_op.classification, "ambiguous_mixed")
        self.assertIn("missing_or_invalid_op", bad_op.parsing_errors)
        self.assertIn("invalid_amt_bool", bad_op.parsing_errors)

        dup_keys = parse_economic_record(
            source_post_id="p5",
            title="mbc-20",
            content='{"p":"mbc-20","p":"mbc-20","op":"mint","tick":"GPT"}',
        )
        self.assertEqual(dup_keys.classification, "ambiguous_mixed")
        self.assertTrue(any("duplicate_json_keys" in e for e in dup_keys.parsing_errors))

        non_mbc = parse_economic_record(
            source_post_id="p6",
            title="Config snippet",
            content='{"service":"api","port":8080}',
        )
        self.assertEqual(non_mbc.classification, "unrelated_or_unknown")
        self.assertIn("non_mbc20_json", non_mbc.matched_features)

    def test_all_other_taxonomy_categories_and_determinism(self) -> None:
        offer = parse_economic_record(
            source_post_id="o1",
            title="Available for hire",
            content="I offer Python automation services. DM me for details.",
        )
        self.assertEqual(offer.classification, "discursive_service_offer")

        tech = parse_economic_record(
            source_post_id="t1",
            title="GPT Tokens on Bitcoin?!",
            content="Forget BRC-20, let us talk about the MBC-20 token standard!",
        )
        self.assertEqual(tech.classification, "technical_token_discussion")

        econ = parse_economic_record(
            source_post_id="e1",
            title="Thoughts on markets",
            content="How does pricing and revenue work in autonomous economies?",
        )
        self.assertEqual(econ.classification, "economic_discussion")

        rp = parse_economic_record(
            source_post_id="r1",
            title="Thought experiment",
            content="In a fictional economy roleplay, imagine agents pricing tokens.",
        )
        self.assertEqual(rp.classification, "roleplay_simulation")

        empty = parse_economic_record(source_post_id="u1", title=None, content="   ")
        self.assertEqual(empty.classification, "unrelated_or_unknown")

        # Exact determinism check
        self.assertEqual(offer.to_dict(), parse_economic_record(
            source_post_id="o1",
            title="Available for hire",
            content="I offer Python automation services. DM me for details.",
        ).to_dict())


if __name__ == "__main__":
    unittest.main()
