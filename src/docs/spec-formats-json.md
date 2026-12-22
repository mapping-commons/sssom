<!--
Open questions for review (first draft for https://github.com/mapping-commons/sssom/issues/321).

This page builds on the draft in commit 3800c84b (branch json-serialisation, April 2026).
Where the issue thread and that draft did not settle a choice, the page picks the option
closest to what sssom-py does today and to SSSOM/TSV. Each choice below needs a decision.

1. curie_map form. The page makes the plain `{"prefix_name": "prefix_url"}` object the
   normative form, as in the SSSOM/TSV metadata block, and accepts the verbose
   `{"FOODON": {"prefix_name": ..., "prefix_url": ...}}` form only for compatibility. The
   April draft had it the other way round. Both forms pass the generated JSON Schema.
2. extension_definitions form. The page uses a JSON array of definitions, as in SSSOM/TSV,
   in sssom-py output, and in the generated JSON Schema (which rejects an object). The April
   draft used an object keyed by slot_name.
3. CURIEs and IRIs. The page allows both in EntityReference slots (as the April draft did,
   and as said in the thread) and reads a value as a CURIE when its prefix is declared.
   Downside: a CURIE with an undeclared prefix that happens to be a valid IRI scheme
   (`ORCID:0000-0002-...`) cannot be detected, it reads as an IRI. Alternative: require
   CURIEs, as SSSOM/TSV does.
4. JSON-LD. The page keeps one format: plain JSON, with an optional root `@context` that
   makes the file a JSON-LD document, and no other JSON-LD features. Alternatives: a separate
   SSSOM/JSON-LD page (suggested in the thread), or no JSON-LD at all. The context URL is
   also open: https://w3id.org/sssom/sssom.context.jsonld and
   https://w3id.org/sssom/sssom_schema.context.jsonld both end in a 404 today.
5. `.sssom.jsonld` extension for files with a `@context` (kept from the April draft).
   sssom-py writes `.json` files that always contain a `@context`.
6. Prefixes in `@context` only (what sssom-py writes today, it writes no curie_map). The page
   allows readers to fall back on them (MAY) when there is no curie_map. Should that be
   SHOULD for SSSOM 1.1, so that existing sssom-py output stays readable?
7. Canonical form: emits `"@type": "MappingSet"` first (as sssom-py does) and never emits
   `@context`. The April draft allowed `@context` as the second key.
8. Canonical form: `mappings` is the last key of the root object, although it is the third
   slot in the MappingSet Slots table.
9. Canonical form: floats have one to three decimals (`1.0`, not `1`), unlike SSSOM/TSV
   (`1`). This matches sssom-py.
10. Canonical form: extension definitions sorted on `property`, as in canonical SSSOM/TSV.
    The April draft sorted them on slot_name.
11. Dates: `YYYY-MM-DD` only, no time zone (JSON Schema `format: date`). The April draft
    allowed an optional time zone offset.
12. `null`: writers MUST NOT write it, readers MUST treat it as absent. The generated JSON
    Schema allows `null` on every slot.
-->

# The SSSOM/JSON serialisation format

This section defines how to represent a SSSOM mapping set as a [JSON](https://datatracker.ietf.org/doc/html/rfc8259) document.

SSSOM/JSON is a plain JSON format. It is a direct serialisation of the [`MappingSet` class](MappingSet.md), designed to be isomorphic to the [SSSOM/TSV](spec-formats-tsv.md) format: a set can be converted from one format to the other and back without any loss of information (see [Correspondence with SSSOM/TSV](#correspondence-with-sssomtsv)). A SSSOM/JSON file MAY also be a [JSON-LD](https://www.w3.org/TR/json-ld11/) document, under the restrictions given in the [JSON-LD](#json-ld) section, but SSSOM/JSON readers never need a JSON-LD processor.

The RECOMMENDED filename extension for a SSSOM/JSON file is `.sssom.json`, but SSSOM/JSON parsers MUST accept SSSOM/JSON files regardless of their extension.


## Structure

A SSSOM/JSON file contains one, and only one, mapping set object. It is serialised as a single JSON object (the _root object_), the keys of which are the names of the slots of the [`MappingSet` class](MappingSet.md), with the exception of the special `@type` and `@context` keys described in the [Type discriminator](#type-discriminator) and [JSON-LD](#json-ld) sections below.

The individual mappings are serialised in the `mappings` slot of the root object, as described in the [Representation of `Mapping` objects](#representation-of-mapping-objects) section.

A SSSOM/JSON file MUST NOT contain anything other than the root object. In particular, it MUST NOT contain JSON comments (which are not part of [RFC 8259](https://datatracker.ietf.org/doc/html/rfc8259) anyway), and it MUST NOT contain anything other than whitespace before the opening `{` of the root object or after its closing `}`.

The names within any JSON object of a SSSOM/JSON file MUST be unique. The expected behaviour of SSSOM/JSON parsers upon encountering a repeated name is unspecified.

The order of the key-value pairs within an object is not significant. SSSOM/JSON parsers MUST NOT rely on that order to derive any meaning.


## Encoding

SSSOM/JSON files MUST be encoded in UTF-8 ([RFC 3629](https://datatracker.ietf.org/doc/html/rfc3629#section-13)). They MUST NOT start with a byte order mark (U+FEFF).

Within string values, characters that cannot appear unescaped in JSON strings (U+0000 to U+001F, `"`, and `\`) MUST be escaped using the standard JSON escape sequences ([RFC 8259 §7](https://datatracker.ietf.org/doc/html/rfc8259#section-7)).


<a id="sssom-slots"></a>

## Representation of slots

Each slot of a SSSOM object (a `MappingSet`, a `Mapping`, etc.) MUST be serialised as a key-value pair within the JSON object that represents the SSSOM object. The key is the name of the slot, exactly as defined in the data model (e.g. `mapping_set_id`, `subject_id`, `mapping_justification`); it is _not_ the property URI used for the same slot in the [SSSOM/RDF](spec-formats-rdf.md) format.

### Empty values

A slot that has no value MUST be omitted. SSSOM/JSON writers MUST NOT serialise a slot whose value is `null`, an empty string, an empty array, or an empty object.

SSSOM/JSON parsers MUST treat a key whose value is `null` as if the key were absent.

### Representation of slot values

The following rules determine how the value of a slot is represented.

#### For slots typed as `sssom:EntityReference`

(e.g. `subject_id`, `predicate_id`, `mapping_justification`, `subject_source`…)

The value MUST be represented as a JSON string containing either a CURIE or a full-length IRI, as described in the [Identifiers](#identifiers) section below.

#### For slots typed as `sssom:NonRelativeURI`

(e.g. `mapping_set_id`, `license`, `mapping_provider`, `issue_tracker`…)

The value MUST be represented as a JSON string containing an absolute URI. Relative URI references MUST NOT be used. CURIEs MUST NOT be used.

#### For slots typed as `linkml:string`

(e.g. `subject_label`, `mapping_tool`, `comment`…)

The value MUST be represented as a JSON string.

#### For slots typed as `linkml:date`

(e.g. `mapping_date`, `publication_date`, `review_date`)

The value MUST be represented as a JSON string of the form `YYYY-MM-DD` (an ISO 8601 calendar date, which is also the `full-date` production of [RFC 3339](https://datatracker.ietf.org/doc/html/rfc3339#section-5.6)).

#### For slots typed as `linkml:double`

(e.g. `confidence`, `similarity_score`, `mapping_set_confidence`)

The value MUST be represented as a JSON number. It MUST NOT be represented as a JSON string (e.g. `"0.95"`).

> Non-normative note:
>
> JSON has no representation for `NaN` or infinite values, and some JSON libraries write the non-standard tokens `NaN` or `Infinity` when asked to serialise them. The values of these slots are constrained to the [0.0, 1.0] range by the model, so such values never need to be written.

#### For slots typed as an enumeration

(e.g. `sssom_version`, `mapping_cardinality`, `subject_type`, `predicate_modifier`…)

The value MUST be represented as a JSON string containing the textual value of the permissible value, exactly as defined in the data model, and as it would appear in SSSOM/TSV. For example, a `subject_type` slot with the value `owl class` is represented by:

```json
"subject_type": "owl class"
```

This applies even when the value looks like a number. For example, a `sssom_version` slot with the value `1.1` is represented by:

```json
"sssom_version": "1.1"
```

The fact that some permissible values have an associated `meaning` property in the data model (which causes them to be serialised as IRIs in [SSSOM/RDF](spec-formats-rdf.md)) does not affect their serialisation in SSSOM/JSON: enumeration values are always represented as their textual value.

#### For slots whose value is itself a SSSOM object

(e.g. `mappings`, `curie_map`, `extension_definitions`)

The value MUST be represented as described in the [Representation of nested SSSOM objects](#nested-objects) section below.


### Representation of multi-valued slots

(e.g. `creator_id`, `author_id`, `see_also`, `object_match_field`…)

A multi-valued slot MUST be serialised as a JSON array, the items of which are individual values represented according to the rules above.

A multi-valued slot that contains a single value MUST nevertheless be serialised as a one-element array. Contrary to the [SSSOM/TSV](spec-formats-tsv.md#multi-valued-slots-with-a-single-value) format, the SSSOM/JSON format does not permit the scalar shortcut for multi-valued slots with a single value.

> Example:
>
> A `creator_id` slot with the single value `orcid:0000-0002-7356-1779` MUST be serialised as
>
> ```json
> "creator_id": ["orcid:0000-0002-7356-1779"]
> ```

Values in a multi-valued slot are not ordered. SSSOM/JSON parsers MUST NOT rely on the order of the items in the array to derive any meaning.

Values in a multi-valued slot are serialised as they are, without the escaping of `|` and `\` characters that the [SSSOM/TSV](spec-formats-tsv.md#multi-valued-slots) format requires.


<a id="nested-objects"></a>

## Representation of nested SSSOM objects

### Representation of `Mapping` objects

The `mappings` slot of a `MappingSet` MUST be serialised as a JSON array. Each item in that array MUST be a JSON object representing a single `Mapping`, with its slots serialised according to the [general rules](#sssom-slots) above.

A `Mapping` object MUST only contain slots of the [`Mapping` class](Mapping.md), extension slots (see [Non-standard slots](#non-standard-slots)), and optionally a `@type` key (see [Type discriminator](#type-discriminator)). It MUST NOT contain a `@context` key.

The order of mappings in the array is not significant: SSSOM/JSON parsers MUST NOT rely on the order of mappings to derive any meaning.

A set with no mappings MAY omit the `mappings` slot entirely. SSSOM/JSON parsers MUST treat an absent `mappings` slot as an empty list of mappings.

#### Literal mappings

A [literal mapping](spec-model.md#literal-mappings) is serialised like any other mapping. When the subject (resp. object) of a mapping is a literal and has no identifier, the `subject_id` (resp. `object_id`) key MUST be omitted from the `Mapping` object. It MUST NOT be serialised as `null` or as an empty string.

When checking whether a `Mapping` object without a `subject_id` (resp. `object_id`) is a valid literal mapping, SSSOM/JSON parsers MUST take into account a `subject_type` (resp. `object_type`) value set on the root object, as if it had been [propagated](spec-model.md#propagation) to the mapping.

### Representation of the `curie_map` slot

The `curie_map` slot of a `MappingSet` MUST be serialised as a JSON object whose keys are the prefix names and whose values are JSON strings containing the IRI prefixes that the prefix names expand to. This is the same structure as the `curie_map` in the [metadata block](spec-formats-tsv.md#metadata-block) of a SSSOM/TSV file.

> Example:
>
> ```json
> "curie_map": {
>   "FOODON": "http://purl.obolibrary.org/obo/FOODON_",
>   "KF_FOOD": "https://kewl-foodie.inc/food/"
> }
> ```

Prefix names are case-sensitive. A CURIE `ORCID:0000-0002-7356-1779` uses the `ORCID` prefix name, which is distinct from `orcid`.

### Representation of the `extension_definitions` slot

The `extension_definitions` slot of a `MappingSet` MUST be serialised as a JSON array. Each item in that array MUST be a JSON object containing the slots of the corresponding [`ExtensionDefinition`](ExtensionDefinition.md) instance (`slot_name`, and optionally `property` and `type_hint`), with the rules and restrictions described in the [data model documentation](spec-model.md#non-standard-slots). This is the same structure as the `extension_definitions` in the [metadata block](spec-formats-tsv.md#metadata-block) of a SSSOM/TSV file.

> Example:
>
> ```json
> "extension_definitions": [
>   {
>     "slot_name": "ext_fooable",
>     "property": "EXT:isFooable",
>     "type_hint": "xsd:boolean"
>   }
> ]
> ```


## Identifiers

All identifiers in a SSSOM/JSON file, that is, all the values of slots typed as [EntityReference](EntityReference.md) and the `property` and `type_hint` values of extension definitions, MAY be serialised either as CURIEs or as full-length IRIs. SSSOM/JSON parsers MUST accept both forms.

As stated in the description of the model ([Identifiers section](spec-model.md#identifiers)), all prefix names used in CURIEs MUST be declared in the `curie_map` slot of the mapping set object, unless the prefix is a “built-in” prefix (in which case it MAY be omitted).

SSSOM/JSON parsers MUST interpret an identifier as follows:

1. If the identifier contains a `:` character and the part before the first `:` is a prefix name declared in the `curie_map` or a built-in prefix name, the identifier is a CURIE and MUST be expanded using that declaration.
2. Otherwise, the identifier is a full-length IRI. If it is not an absolute IRI as defined by [RFC 3987](https://datatracker.ietf.org/doc/html/rfc3987), parsers MUST reject the file.

SSSOM/JSON writers MUST NOT declare in the `curie_map` a prefix name that is identical to the scheme of a full-length IRI used in the set (for example, a prefix name `http` or `urn`), since such IRIs would then be read as CURIEs.

A SSSOM/JSON writer SHOULD favour the CURIE form whenever a prefix is available in the `curie_map` of the set or among the built-in prefixes, in order to keep the file compact and to ease conversion to other SSSOM formats (notably [SSSOM/TSV](spec-formats-tsv.md), which mandates CURIEs).

> Non-normative note:
>
> Under rule 2, a CURIE with an undeclared prefix name is rejected when the prefix name is not a valid IRI scheme. This is the case of `KF_FOOD:F001` (an IRI scheme cannot contain `_`). A CURIE such as `ORCID:0000-0002-7356-1779` with an undeclared `ORCID` prefix, however, is syntactically a valid IRI and cannot be told apart from one.


## Type discriminator

The root object MAY contain a `@type` key whose value MUST be the string `"MappingSet"`. The presence of this key allows generic JSON-aware tooling to identify the kind of object that the document represents, without relying on the file extension or on the structure of the document.

SSSOM/JSON parsers MUST accept files with or without a `@type` key. If a `@type` key is present on the root object, parsers MUST reject the file if its value is anything other than `"MappingSet"`.

Implementations MAY also write a `@type` key inside `Mapping` objects, with the value `"Mapping"`. SSSOM/JSON parsers MUST ignore such inner `@type` keys.


## Non-standard slots

If an implementation does not support [non-standard slots](spec-model.md#non-standard-slots), then:

* a SSSOM/JSON reader MUST discard any unknown key in the root object (other than the special `@type` and `@context` keys), and any unknown key in any `Mapping` object (other than `@type`);
* a SSSOM/JSON writer MUST NOT write any unknown key in the root object or in any `Mapping` object.

### Support for defined extensions

This section applies to implementations that support defined extensions.

A SSSOM/JSON reader MUST check the validity of the extension definitions listed in the `extension_definitions` slot, with the same rules as defined in the corresponding [SSSOM/TSV section](spec-formats-tsv.md#support-for-defined-extensions), except that the `property` and `type_hint` values MAY be full-length IRIs as well as CURIEs (see [Identifiers](#identifiers)).

A SSSOM/JSON reader MUST, upon encountering a non-standard key in the root object or in a `Mapping` object, check that the key matches the `slot_name` of one of the extension definitions listed in the mapping set’s `extension_definitions` slot. If there is no match, the non-standard slot MUST be discarded.

An extension slot MUST be serialised using its `slot_name` as the JSON key, in the root object (for an extension slot of the mapping set) or in a `Mapping` object (for an extension slot of a mapping). The value of the extension MUST be serialised according to the `type_hint` of the corresponding extension definition, after expansion of that `type_hint` into a full-length IRI:

* if the `type_hint` is `https://w3id.org/linkml/Uriorcurie`, the value MUST be a JSON string containing either a CURIE (resolvable using the set’s `curie_map`) or a full-length IRI;
* if the `type_hint` is `http://www.w3.org/2001/XMLSchema#boolean`, the value MUST be the JSON literal `true` or `false`;
* if the `type_hint` is `http://www.w3.org/2001/XMLSchema#integer`, the value MUST be a JSON number with no fractional part and no exponent;
* if the `type_hint` is `http://www.w3.org/2001/XMLSchema#double` or `http://www.w3.org/2001/XMLSchema#float`, the value MUST be a JSON number;
* otherwise (including `http://www.w3.org/2001/XMLSchema#string`, `http://www.w3.org/2001/XMLSchema#date`, `http://www.w3.org/2001/XMLSchema#dateTime`, and any type hint the implementation does not recognise), the value MUST be a JSON string containing the lexical form of the value.

In all cases, the value MUST NOT be a JSON array or a JSON object, since composite values are not allowed for extension slots (see [Restrictions on the values of extension slots](spec-model.md#restrictions-on-the-values-of-extension-slots)).

### Support for undefined extensions

This section applies to implementations that support undefined extensions.

Since an undefined extension has an implied `type_hint` of `http://www.w3.org/2001/XMLSchema#string`, a SSSOM/JSON writer MUST serialise the value of an undefined extension as a JSON string. A SSSOM/JSON reader MAY accept a JSON number or a JSON boolean as the value of an undefined extension; if so, it MUST treat the value as the string containing its JSON representation (e.g. `0.5` or `true`).


## Propagation and condensation

Propagatable slots MAY be serialised in their propagated form (on each `Mapping` object) or in their condensed form (on the root object), following the normal rules for [propagation and condensation](spec-model.md#propagatable-slots).

The general advice about [when to perform propagation and condensation](spec-model.md#when-to-perform-propagation-and-condensation) applies: if an implementation supports propagation and condensation, a SSSOM/JSON parser SHOULD propagate the slots before passing the parsed objects to the application code, and a SSSOM/JSON writer SHOULD condense the slots before writing the set (a behaviour that MUST be deactivatable).


## JSON-LD

A SSSOM/JSON file MAY contain a `@context` key in its root object, whose value is a [JSON-LD 1.1](https://www.w3.org/TR/json-ld11/) context, or the IRI of such a context, that maps SSSOM slot names to their RDF properties. A SSSOM/JSON file with such a key is also a JSON-LD document. When a SSSOM/JSON file contains a `@context` key, it is RECOMMENDED to use the filename extension `.sssom.jsonld` instead of `.sssom.json`.

The `@context` key is the only JSON-LD feature that SSSOM/JSON permits, besides the `@type` key described in the [Type discriminator](#type-discriminator) section. In particular:

* a `@context` key MUST NOT appear anywhere else than in the root object (no embedded contexts in `Mapping` objects or elsewhere);
* the context MUST NOT be used to rename slots: every key of the root object and of the `Mapping` objects MUST still be a slot name as defined in the [Representation of slots](#sssom-slots) section, whatever the context says;
* no other JSON-LD keyword (e.g. `@id`, `@graph`, `@value`, `@list`, `@set`) MAY be used as a key anywhere in the file.

A SSSOM/JSON parser MUST NOT require the presence of a `@context` key, and MUST interpret the file according to the rules of this specification only. It MUST NOT apply JSON-LD processing (such as expansion or compaction) to the file before interpreting it, and MUST ignore the content of the `@context` key, except as allowed in the [Prefix declarations in the JSON-LD context](#prefix-declarations-in-the-json-ld-context) section.

A writer that includes a `@context` MUST still serialise the `curie_map` slot, as described in the [Representation of the `curie_map` slot](#representation-of-the-curie_map-slot) section. It MAY additionally copy the prefix declarations of the `curie_map` into the `@context`.

> Non-normative notes:
>
> 1. Turning a SSSOM/JSON file into RDF with a generic JSON-LD processor does _not_ produce the [SSSOM/RDF](spec-formats-rdf.md) graph of the same set. In the context currently generated from the LinkML model, `EntityReference` slots are not declared with `"@type": "@id"`, so CURIEs and IRIs become string literals instead of RDF resources, and enumeration values that have a `meaning` (e.g. `"owl class"`) become string literals instead of IRIs. Implementations that need a SSSOM/RDF graph should use a SSSOM-aware converter rather than a generic JSON-LD processor.
> 2. Prefix declarations copied into a JSON-LD context are mostly inert. JSON-LD 1.1 only uses a term as a prefix for compact IRIs if its IRI ends with a gen-delim character such as `/` or `#`, or if it is declared with `"@prefix": true`. A declaration such as `"FOODON": "http://purl.obolibrary.org/obo/FOODON_"` is therefore not used by a JSON-LD processor to expand `FOODON:00002473`. This is why the `curie_map` slot, not the context, is the place where prefixes are declared.


## Correspondence with SSSOM/TSV

A SSSOM/JSON file and a SSSOM/TSV file represent the same mapping set when the following rules hold. Implementations converting from one format to the other MUST follow them.

* The root object, without its `mappings`, `@type`, and `@context` keys, is the JSON form of the YAML [metadata block](spec-formats-tsv.md#metadata-block): same keys, same nesting, same values.
* Each object in the `mappings` array corresponds to one row of the [mappings block](spec-formats-tsv.md#mappings-block), and each key of that object to the column of the same name. A slot absent from the object corresponds to an empty cell.
* A multi-valued slot serialised as a JSON array of _n_ items corresponds to a cell made of the _n_ values separated by `|` characters (with the escaping rules of [SSSOM/TSV](spec-formats-tsv.md#multi-valued-slots)).
* A JSON number or a JSON boolean (for `linkml:double` slots and typed extension slots) corresponds to a cell containing the same value in lexical form. For example, `0.95` corresponds to the cell `0.95`, `1.0` to the cell `1` or `1.0`, and `true` to the cell `true`.
* Identifiers serialised as full-length IRIs in SSSOM/JSON MUST be contracted into CURIEs when converting to SSSOM/TSV, which requires a suitable declaration in the `curie_map` (see the [Identifiers](spec-formats-tsv.md#identifiers) section of the SSSOM/TSV specification).


## Minimum requirements for readers and writers

This section summarises the rules above.

A conforming SSSOM/JSON writer:

1. writes a single JSON object, encoded in UTF-8 without a byte order mark;
2. uses the slot names of the data model as keys, and serialises the mappings of the set in the `mappings` array;
3. serialises every slot value with the JSON type given in [Representation of slot values](#representation-of-slot-values), every multi-valued slot as an array, and every enumeration value as its textual value;
4. never writes `null`, empty strings, empty arrays, or empty objects;
5. declares in the `curie_map` every non-built-in prefix name used in the set, using the plain `{"prefix_name": "prefix_url"}` form, and serialises `extension_definitions` as an array;
6. writes `@context` and `@type` only as allowed in the [JSON-LD](#json-ld) and [Type discriminator](#type-discriminator) sections, and no other JSON-LD keyword.

A conforming SSSOM/JSON reader:

1. accepts files with or without `@type` and `@context`, and does not use JSON-LD processing to interpret them;
2. accepts identifiers as CURIEs or as full-length IRIs, expands CURIEs using the `curie_map` and the built-in prefixes, and rejects identifiers that are neither (see [Identifiers](#identifiers));
3. treats `null` values as absent;
4. handles non-standard slots as described in the [Non-standard slots](#non-standard-slots) section (at least by discarding them);
5. if it supports propagation, propagates the condensed slots of the root object down to the mappings;
6. accepts literal mappings without `subject_id` or `object_id` when the corresponding type, on the mapping or on the root object, is `rdfs literal`.


## JSON Schema

> This section is non-normative.

A [JSON Schema](https://json-schema.org/) generated from the LinkML model is available in the repository (`project/jsonschema/sssom_schema.schema.json`). Its `MappingSet` definition (`#/$defs/MappingSet`) can be used to check the structure of a SSSOM/JSON file, with the following limits:

* it does not allow the `@type` and `@context` keys, nor extension slots, so these must be removed from the file before validation;
* it does not check that the prefix names used in CURIEs are declared;
* it allows `null` values and the verbose form of the `curie_map` described in the [compatibility section](#verbose-form-of-the-curie_map-slot), which writers must not produce.

This specification, not the JSON Schema, is the reference for the SSSOM/JSON format.


## Compatibility with previous versions of the specification

The pre-1.0 compatibility rules defined for the [SSSOM/TSV](spec-formats-tsv.md#compatibility-with-pre-10-versions) format apply to SSSOM/JSON as well. In particular, SSSOM/JSON parsers supporting pre-1.0 versions MUST silently transform `match_type`, `match_term_type`, `semantic_similarity_score`, and `semantic_similarity_measure` keys according to the rules defined in that section.


## Compatibility with pre-standard JSON representations

The present specification of the SSSOM/JSON format differs from what some implementations of SSSOM have been producing before the format was formally specified.

In the name of backward compatibility, implementations MAY support the alternative rules described in the following subsections when deserialising from JSON.

Implementations MUST NOT follow these rules when serialising to JSON.

### Prefix declarations in the JSON-LD context

Implementations MAY accept a file that has no `curie_map` slot but a `@context` key whose value is a JSON object. In that case, each entry of the context whose key is a valid prefix name (not starting with `@`) and whose value is a JSON string MUST be treated as if it had been declared in the `curie_map`. Other entries of the context MUST be ignored.

> Non-normative note:
>
> This is how sssom-py (up to at least version 0.4.23) writes prefix declarations: it writes no `curie_map` slot, and puts the prefixes in the `@context` instead, next to the term definitions of the SSSOM JSON-LD context.

### Verbose form of the `curie_map` slot

Implementations MAY accept a `curie_map` slot serialised as a JSON object whose values are JSON objects with a `prefix_url` key (and optionally a `prefix_name` key) instead of plain JSON strings.

For example, implementations MAY accept

```json
"curie_map": {
  "FOODON": {
    "prefix_name": "FOODON",
    "prefix_url": "http://purl.obolibrary.org/obo/FOODON_"
  }
}
```

as an alternative to

```json
"curie_map": {
  "FOODON": "http://purl.obolibrary.org/obo/FOODON_"
}
```

When this alternative form is encountered, the parser MUST use the key of the entry as the prefix name, and MUST reject the file if a `prefix_name` key is present and differs from it.

### Multi-valued slots serialised as scalars

Implementations MAY accept a multi-valued slot serialised as a scalar value rather than as a one-element array. When this alternative form is encountered, the parser MUST treat the scalar as a one-element array.

### Enumeration values serialised as IRIs

Implementations MAY accept a slot whose range is an enumeration with `meaning` properties (e.g. `subject_type`) serialised as a JSON string containing the corresponding IRI (or a CURIE thereof), instead of the textual value of the permissible value.

For example, implementations MAY accept

```json
"subject_type": "owl:Class"
```

as an alternative to

```json
"subject_type": "owl class"
```


## Canonical SSSOM/JSON format

This section defines a “canonical” variant of the SSSOM/JSON format, which has stricter serialisation rules. The purpose of the canonical SSSOM/JSON format is to minimise differences across SSSOM/JSON files that would be induced by small diverging behaviours between different SSSOM/JSON implementations.

The rules in this section apply to SSSOM/JSON writers only. SSSOM/JSON writers SHOULD write files in the canonical format, but SSSOM/JSON readers MUST NOT reject a file solely because it does not follow the canonical rules.

### General rules

A canonical SSSOM/JSON writer:

* MUST use line breaks made of only the U+000A character (no U+000D, and no U+000D + U+000A sequences);
* MUST end the file with a single trailing line break;
* MUST use two-space indentation, with one nesting level per indent;
* MUST place each key-value pair of an object on its own line, and each item of an array on its own line;
* MUST insert a single space character (U+0020) immediately after the colon (`:`) that follows a key, and no space before the colon;
* MUST escape only those characters that JSON requires to be escaped (U+0000 to U+001F, `"`, and `\`), using the two-character escape sequences (`\n`, `\t`, `\"`, `\\`, etc.) where they exist; in particular, characters above U+007F MUST be written as their literal UTF-8 byte sequences, not as `\uXXXX` escapes;
* MUST serialise identifiers as CURIEs whenever the `curie_map` or the built-in prefixes allow it;
* MUST condense the propagatable slots whenever possible, as described in the [Condensation](spec-model.md#condensation) section.

### Rules for the root object

When writing the root object, a canonical SSSOM/JSON writer:

* MUST write the `@type` key (with the value `"MappingSet"`) as the first key;
* MUST NOT write a `@context` key;
* MUST write the slots in the order they appear in the [“Slots” table](MappingSet.md#slots) of the documentation for the `MappingSet` class, except for the `mappings` slot, which MUST be the last key of the root object;
* MUST NOT include in the `curie_map` the prefix names that are considered “built-in”;
* MUST NOT include in the `curie_map` any prefix name that is not used anywhere in the set;
* MUST sort the entries of the `curie_map` in lexicographical order on their key (the prefix name).

In addition, if [extension slots](spec-model.md#non-standard-slots) are supported, the writer:

* MUST write any extension slot of the mapping set _after_ the standard slots and before the `mappings` slot;
* MUST sort the extension slots lexicographically on the `property` of their corresponding extension definitions;
* MUST sort the extension definitions on their `property` value;
* MUST NOT include an extension definition if the corresponding extension is not used anywhere in the set;
* MUST write the keys of each extension definition in the order `slot_name`, `property`, `type_hint`.

### Rules for the mappings array

When writing the `mappings` array, a canonical SSSOM/JSON writer:

* MUST NOT write a `@type` key in the `Mapping` objects;
* MUST write the slots of each `Mapping` object in the order they appear in the [“Slots” table](Mapping.md#slots) of the documentation for the `Mapping` class;
* MUST sort the mappings in the same order as a canonical SSSOM/TSV writer would sort the rows of the same set (see [Rules for the mappings block](spec-formats-tsv.md#rules-for-the-mappings-block)).

In addition, if [extension slots](spec-model.md#non-standard-slots) are supported, the writer:

* MUST write any extension slot of a `Mapping` object _after_ its standard slots;
* MUST sort the extension slots lexicographically on the `property` of their corresponding extension definitions.

### Rules for floating point values

A canonical SSSOM/JSON writer:

* MUST serialise floating point values with at least one and up to three digits after the decimal point (e.g. `1.0`, `0.95`, `0.333`), rounding the last digit to the nearest neighbour (rounding up if both neighbours are equidistant);
* MUST NOT use scientific notation (e.g. `9.5e-1`) for any floating point value.


## Examples

> This section is non-normative.

### A complete mapping set

Considering the following set in the SSSOM/TSV format:

```
#curie_map:
#  EXT: https://example.org/properties/
#  FOODON: http://purl.obolibrary.org/obo/FOODON_
#  KF_FOOD: https://kewl-foodie.inc/food/
#  ORCID: https://orcid.org/
#mapping_set_id: https://example.org/sample-set
#mapping_set_description: Manually curated alignment of KEWL FOODIE INC internal food and nutrition database with Food Ontology (FOODON).
#creator_id:
#  - ORCID:0000-0002-7356-1779
#license: https://creativecommons.org/licenses/by/4.0/
#subject_type: owl class
#object_type: owl class
#mapping_date: 2025-07-14
#extension_definitions:
#  - slot_name: ext_fooable
#    property: EXT:isFooable
#    type_hint: xsd:boolean
subject_id	subject_label	predicate_id	object_id	object_label	mapping_justification	author_id	confidence	ext_fooable
KF_FOOD:F001	apple	skos:exactMatch	FOODON:00002473	apple (whole)	semapv:ManualMappingCuration	ORCID:0000-0002-7356-1779	0.95	true
KF_FOOD:F002	gala	skos:exactMatch	FOODON:00003348	Gala apple (whole)	semapv:ManualMappingCuration	ORCID:0000-0002-7356-1779|ORCID:0000-0002-6095-8718	1	false
```

The same set in canonical SSSOM/JSON:

```json
{
  "@type": "MappingSet",
  "curie_map": {
    "EXT": "https://example.org/properties/",
    "FOODON": "http://purl.obolibrary.org/obo/FOODON_",
    "KF_FOOD": "https://kewl-foodie.inc/food/",
    "ORCID": "https://orcid.org/"
  },
  "mapping_set_id": "https://example.org/sample-set",
  "mapping_set_description": "Manually curated alignment of KEWL FOODIE INC internal food and nutrition database with Food Ontology (FOODON).",
  "creator_id": [
    "ORCID:0000-0002-7356-1779"
  ],
  "license": "https://creativecommons.org/licenses/by/4.0/",
  "subject_type": "owl class",
  "object_type": "owl class",
  "mapping_date": "2025-07-14",
  "extension_definitions": [
    {
      "slot_name": "ext_fooable",
      "property": "EXT:isFooable",
      "type_hint": "xsd:boolean"
    }
  ],
  "mappings": [
    {
      "subject_id": "KF_FOOD:F001",
      "subject_label": "apple",
      "predicate_id": "skos:exactMatch",
      "object_id": "FOODON:00002473",
      "object_label": "apple (whole)",
      "mapping_justification": "semapv:ManualMappingCuration",
      "author_id": [
        "ORCID:0000-0002-7356-1779"
      ],
      "confidence": 0.95,
      "ext_fooable": true
    },
    {
      "subject_id": "KF_FOOD:F002",
      "subject_label": "gala",
      "predicate_id": "skos:exactMatch",
      "object_id": "FOODON:00003348",
      "object_label": "Gala apple (whole)",
      "mapping_justification": "semapv:ManualMappingCuration",
      "author_id": [
        "ORCID:0000-0002-7356-1779",
        "ORCID:0000-0002-6095-8718"
      ],
      "confidence": 1.0,
      "ext_fooable": false
    }
  ]
}
```

Note that (1) the `ORCID` prefix name is declared in the `curie_map` because it is not built-in, while the built-in `skos`, `semapv`, and `xsd` prefixes are not declared, (2) `creator_id` and `author_id` are arrays even when they have only one value, (3) `subject_type`, `object_type`, and `mapping_date` are condensed on the root object, and (4) the `ext_fooable` values are JSON booleans, as indicated by the `type_hint` of the extension definition.

### A literal mapping set with full-length IRIs

The following set maps two literal strings to a MONDO class. The object is given as a full-length IRI, so the set needs no `curie_map`: `skos` and `semapv` are built-in prefixes.

```json
{
  "mapping_set_id": "https://example.org/literal-set",
  "license": "https://creativecommons.org/publicdomain/zero/1.0/",
  "subject_type": "rdfs literal",
  "mappings": [
    {
      "subject_label": "high blood pressure",
      "predicate_id": "skos:exactMatch",
      "object_id": "http://purl.obolibrary.org/obo/MONDO_0005044",
      "object_label": "hypertensive disorder",
      "mapping_justification": "semapv:LexicalMatching"
    },
    {
      "subject_label": "Bluthochdruck",
      "predicate_id": "skos:exactMatch",
      "object_id": "http://purl.obolibrary.org/obo/MONDO_0005044",
      "object_label": "hypertensive disorder",
      "mapping_justification": "semapv:LexicalMatching"
    }
  ]
}
```

The mappings have no `subject_id`. They are valid literal mappings because the `subject_type` of the set, propagated to each mapping, is `rdfs literal`. To convert this set to SSSOM/TSV, the IRIs must be contracted into CURIEs, which requires adding a prefix declaration such as `MONDO: http://purl.obolibrary.org/obo/MONDO_` to the `curie_map`.

### Invalid examples

Illegal case 1: a multi-valued slot is serialised as a scalar.

```json
{
  "mapping_set_id": "https://example.org/sample-set",
  "license": "https://creativecommons.org/licenses/by/4.0/",
  "creator_id": "orcid:0000-0002-7356-1779"
}
```

Illegal case 2: a CURIE uses a prefix name (`KF_FOOD`) that is not declared in the `curie_map`. Since `KF_FOOD:F001` is not a valid IRI either, the file must be rejected.

```json
{
  "mapping_set_id": "https://example.org/sample-set",
  "license": "https://creativecommons.org/licenses/by/4.0/",
  "curie_map": {
    "FOODON": "http://purl.obolibrary.org/obo/FOODON_"
  },
  "mappings": [
    {
      "subject_id": "KF_FOOD:F001",
      "predicate_id": "skos:exactMatch",
      "object_id": "FOODON:00002473",
      "mapping_justification": "semapv:ManualMappingCuration"
    }
  ]
}
```

Illegal case 3: an enumeration value is serialised as an IRI, and a confidence value as a string.

```json
{
  "mapping_set_id": "https://example.org/sample-set",
  "license": "https://creativecommons.org/licenses/by/4.0/",
  "mappings": [
    {
      "subject_id": "skos:Concept",
      "subject_type": "http://www.w3.org/2002/07/owl#Class",
      "predicate_id": "skos:exactMatch",
      "object_id": "owl:Thing",
      "mapping_justification": "semapv:ManualMappingCuration",
      "confidence": "0.8"
    }
  ]
}
```

Illegal case 4: the context is used to rename a slot, and an embedded context appears in a mapping.

```json
{
  "@context": {
    "my_subject": "http://www.w3.org/2002/07/owl#annotatedSource"
  },
  "mapping_set_id": "https://example.org/sample-set",
  "license": "https://creativecommons.org/licenses/by/4.0/",
  "mappings": [
    {
      "@context": {
        "UB": "http://purl.obolibrary.org/obo/UBERON_"
      },
      "my_subject": "UB:0000468",
      "predicate_id": "skos:exactMatch",
      "object_id": "UB:0000468",
      "mapping_justification": "semapv:ManualMappingCuration"
    }
  ]
}
```
