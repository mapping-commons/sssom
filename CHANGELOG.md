# Changelog for SSSOM

## Next

- Add `composed entity expression` as a new value in the `EntityType` enumeration ([issue](https://github.com/mapping-commons/sssom/issues/402)).
- Add `predicate_type` slot (previously defined but unused) to the `Mapping` and `MappingSet` classes ([issue](https://github.com/mapping-commons/sssom/issues/404)).
- Add `similarity_measure` slot to the `MappingSet` class ([issue](https://github.com/mapping-commons/sssom/issues/411)).
- Add `sssom_version` slot to the `MappingSet` class ([issue](https://github.com/mapping-commons/sssom/issues/439)).
- Change the type of the `see_also` slot to `xsd:anyURI` ([issue](https://github.com/mapping-commons/sssom/issues/422)).
- Add `mapping_set_confidence` slot to the `MappingSet` class ([issue](https://github.com/mapping-commons/sssom/issues/438)).
- Updated the RDF binding of sssom:publication_date from dcterms:created to dcterms:issued, which is the more appropriate property to use in this case.
- Add `mapping_tool_id` slot to the `Mapping` and `MappingSet` classes ([issue](https://github.com/mapping-commons/sssom/issues/449)).
- Add `record_id` slot to the `Mapping` class ([issue](https://github.com/mapping-commons/sssom/issues/359)).
- Change all URI-typed slots to clarify that they expect _non-relative_ URIs as values ([issue](https://github.com/mapping-commons/sssom/issues/448)).
- Add `curation_rule` and `curation_rule_text` to the `MappingSet` class and made propagatable ([issue](https://github.com/mapping-commons/sssom/issues/464)).
- Add `cardinality_scope` slot ([issue](https://github.com/mapping-commons/sssom/issues/467)).
- Add new value `0:0` to the `mapping_cardinality_enum` ([issue](https://github.com/mapping-commons/sssom/issues/477)).
- Add specification for the RDF serialisation ([discussion](https://github.com/mapping-commons/sssom/discussions/454)).
- Development snapshots of SSSOM schema can now be released using GitHub's pre-release feature ([issue](https://github.com/mapping-commons/sssom/issues/490)).
- Add `review_date` slot ([issue](https://github.com/mapping-commons/sssom/issues/511)).
- Add `reviewer_agreement` slot ([issue](https://github.com/mapping-commons/sssom/issues/510)).
- Allow encoding pipe characters in multi-valued slots in SSSOM/TSV format ([issue](https://github.com/mapping-commons/sssom/issues/429)).
- Specify a standard SSSOM hashing function ([issue](https://github.com/mapping-commons/sssom/issues/436)).
- Add `derived_from` slot ([issue](https://github.com/mapping-commons/sssom/issues/537)).
- Clarify that 1:n and n:1 mapping records are always to be interpreted as independent records ([issue](https://github.com/mapping-commons/sssom/issues/540)).
- Fix the RDF binding of the `owl data property` value of the `EntityType` enumeration: SSSOM/RDF now uses `owl:DatatypeProperty` instead of the non-existent `owl:DataProperty`. Values in SSSOM/TSV and SSSOM/JSON are unchanged ([issue](https://github.com/mapping-commons/sssom/issues/599)).
- Move SSSOM/TSV-specific slot examples (`|`-separated values of multivalued slots) out of `examples` into a new `examples_tsv` schema annotation, shown in the documentation under "Examples in SSSOM/TSV", so they no longer appear in the generated JSON Schema. Each of these slots keeps a two-value example in `examples`, written as two separate example values, which the JSON Schema shows as one two-item array ([issue](https://github.com/mapping-commons/sssom/issues/584)).
- Miscellaneous clarifications to the specification ([issue](https://github.com/mapping-commons/sssom/issues/601)).

## SSSOM version 1.0.0

- Add the concept of "propagatable slots".
- Add the `curie_map` to the model (instead of it being a specificity of the SSSOM/TSV format).
- Add the concept of "extension slots".
- Add the concept of "literal mappings".
- Add the entity reference `sssom:NoTermFound` to express the concept of an "unmapped entity" ([issue](https://github.com/mapping-commons/sssom/issues/28))
- Replace `semantic_similarity_score` with `similarity_score` and `semantic_similarity_measure` with `similarity_measure` in the data model ([issue](https://github.com/mapping-commons/sssom/issues/385))

## SSSOM version 0.15.1

- Add recommendation to sort the keys in the YAML metadata block.
- Double-typed slots explicitly constrained to the [0.0,1.0] range, as per their description.

## SSSOM version 0.15.0

- Add issue_tracker_item and issue_tracker [model elements](https://github.com/mapping-commons/sssom/pull/259).

## SSSOM version 0.13.0

- The necessity of the "canonical column ordering" was downgraded from MUST to SHOULD (https://github.com/mapping-commons/sssom/pull/285)
- Documents clearly that built-in prefixes MUST NOT be redefined (https://github.com/mapping-commons/sssom/pull/285)

## SSSOM version 0.11.0

- see https://github.com/mapping-commons/sssom/releases/tag/0.11.0

### Summary

#### New elements:
- `mapping_set_title` to capture a human readable title for a mapping set
- `registry_title` and `registry_description` to capture the human readable title and description of an SSSOM mapping set registry
- `curation_rule` to capture a (potentially) complex (set of) condition(s) executed by an agent (usually human) that led to the establishment of a mapping. 

#### Updated elements:
- Adding mapping_source slot to Mapping by @matentzn in #230
- Improve documentation for `subject_category` and `object_category` elements

#### Documentation
- Compiled a list of all SSSOM talks: https://mapping-commons.github.io/sssom/presentations/
- Document chaining rules: https://mapping-commons.github.io/sssom/chaining_rules/

#### Quality control and Technical infrastructure

- Make adding a concrete SSSOM example part of the new element request
- Adding QC checks for example SSSOM files hosted in the repo

## SSSOM version 0.10.1

- see https://github.com/mapping-commons/sssom/releases/tag/0.10.1

## SSSOM version 0.9.4

- see https://github.com/mapping-commons/sssom/releases/tag/0.9.4

## SSSOM version 0.9.3

- see https://github.com/mapping-commons/sssom/releases/tag/0.9.3
- Major change: Changed `match_type` logic to `mapping_justification` ([issue](https://github.com/mapping-commons/sssom/issues/150)).


## SSSOM version 0.9.2

- see https://github.com/mapping-commons/sssom/releases/tag/0.9.2

## SSSOM version 0.9.1

- see https://github.com/mapping-commons/sssom/releases/tag/0.9.1

## SSSOM version 0.9.0
- Initial release
- see https://github.com/mapping-commons/sssom/releases/tag/0.9.0
