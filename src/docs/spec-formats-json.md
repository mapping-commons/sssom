<!--
Open questions for review (second draft for https://github.com/mapping-commons/sssom/issues/321).

This draft follows one principle: SSSOM/JSON is the JSON form that LinkML defines for the
MappingSet class, so that an implementation can read and write it with LinkML's own JSON
loader, JSON dumper, and generated JSON Schema, plus the short list of rules given in the
"Rules beyond the LinkML JSON form" section. The questions of the first draft that could be
settled by checking what LinkML (1.12.1) does are settled in the text. These remain open:

1. Identifiers: the page allows CURIEs and IRIs, as the LinkML `uriorcurie` type does, and
   tells them apart with the rule LinkML itself uses (a value containing `://` is an IRI,
   anything else is a CURIE). Alternative: CURIEs only, as in SSSOM/TSV. Then every JSON
   string value would be identical to the TSV cell, and converting to TSV could never fail.
2. Extension slot values: typed JSON values derived from the type_hint (`true`, `1`, `0.5`),
   or always JSON strings, as in SSSOM/TSV? Strings would need no type_hint to read or write.
3. Adding `extra_slots` to the `mapping set` and `mapping` classes would make the generated
   JSON Schema accept extension slots (checked on a copy of the schema). linkml-runtime's
   Python classes and json_loader still reject unknown keys, so readers would still have to
   set extension slots aside before loading. Worth a schema change, in a separate PR?
4. The JSON-LD context URL: https://w3id.org/sssom/sssom.context.jsonld and
   https://w3id.org/sssom/sssom_schema.context.jsonld both end in a 404 today. Which one do we
   publish? And do we keep recommending `.sssom.jsonld` for files with a `@context`?
5. The canonical form writes no `@type` key, so that a canonical file (without extension
   slots) validates against the generated JSON Schema as it is. LinkML's json_dumper and
   sssom-py write `"@type": "MappingSet"` by default. The first draft required `@type` first.
-->

# The SSSOM/JSON serialisation format

This section defines how to represent a SSSOM mapping set as a [JSON](https://datatracker.ietf.org/doc/html/rfc8259) document.

SSSOM/JSON is a plain JSON format. It is the JSON form of the [`MappingSet` class](MappingSet.md) as defined by [LinkML](https://linkml.io/linkml/), the language in which the [SSSOM model](spec-model.md) is written. In other words, a SSSOM/JSON file is what a LinkML JSON serialiser writes for a `MappingSet` object, and what a LinkML JSON parser and the [JSON Schema](#json-schema) generated from the model accept, with a small number of additional rules that are summarised in the [Rules beyond the LinkML JSON form](#rules-beyond-the-linkml-json-form) section.

SSSOM/JSON is designed to be isomorphic to the [SSSOM/TSV](spec-formats-tsv.md) format: a set can be converted from one format to the other and back without any loss of information, provided that every identifier written as a full-length IRI can be contracted into a CURIE (see [Correspondence with SSSOM/TSV](#correspondence-with-sssomtsv)).

A SSSOM/JSON file MAY also be a [JSON-LD](https://www.w3.org/TR/json-ld11/) document, under the restrictions given in the [JSON-LD](#json-ld) section, but SSSOM/JSON readers never need a JSON-LD processor.

The RECOMMENDED filename extension for a SSSOM/JSON file is `.sssom.json`, but SSSOM/JSON parsers MUST accept SSSOM/JSON files regardless of their extension.


## Structure

A SSSOM/JSON file contains one, and only one, mapping set object. It is serialised as a single JSON object (the _root object_), the keys of which are the names of the slots of the [`MappingSet` class](MappingSet.md), with the exception of the special `@type` and `@context` keys described in the [Type designator](#type-designator) and [JSON-LD](#json-ld) sections below, and of [extension slots](#non-standard-slots).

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

SSSOM/JSON parsers MUST treat a key whose value is `null`, an empty string, an empty array, or an empty object as if the key were absent.

> Non-normative note:
>
> This is how LinkML handles `null`, empty arrays, and empty objects. LinkML keeps empty strings as values, but SSSOM does not, since an empty string cannot be told apart from an absent value in [SSSOM/TSV](spec-formats-tsv.md).

### Representation of slot values

The following rules determine how the value of a slot is represented.

#### For slots typed as `sssom:EntityReference`

(e.g. `subject_id`, `predicate_id`, `mapping_justification`, `subject_source`…)

The value MUST be represented as a JSON string containing either a CURIE or a full-length IRI, as described in the [Identifiers](#identifiers) section below.

#### For slots typed as `sssom:NonRelativeURI`

(e.g. `mapping_set_id`, `license`, `mapping_provider`, `issue_tracker`…)

The value MUST be represented as a JSON string containing an absolute URI. Relative URI references MUST NOT be used. The value is always read as a URI and is never expanded as a CURIE, even when it starts with a prefix name declared in the `curie_map`.

#### For slots typed as `linkml:string`

(e.g. `subject_label`, `mapping_tool`, `comment`…)

The value MUST be represented as a JSON string.

#### For slots typed as `linkml:date`

(e.g. `mapping_date`, `publication_date`, `review_date`)

The value MUST be represented as a JSON string of the form `YYYY-MM-DD` (an ISO 8601 calendar date, which is also the `full-date` production of [RFC 3339](https://datatracker.ietf.org/doc/html/rfc3339#section-5.6)), with no time and no time zone.

#### For slots typed as `linkml:double`

(e.g. `confidence`, `similarity_score`, `mapping_set_confidence`)

The value MUST be represented as a JSON number. It MUST NOT be represented as a JSON string (e.g. `"0.95"`). A number without a fractional part (e.g. `1`) is a valid value.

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

The fact that some permissible values have an associated `meaning` property in the data model (which causes them to be serialised as IRIs in [SSSOM/RDF](spec-formats-rdf.md)) does not affect their serialisation in SSSOM/JSON: enumeration values are always represented as their textual value. This is how LinkML serialises enumeration values in JSON.

#### For slots whose value is itself a SSSOM object

(e.g. `mappings`, `curie_map`, `extension_definitions`)

The value MUST be represented as described in the [Representation of nested SSSOM objects](#nested-objects) section below.


### Representation of multi-valued slots

(e.g. `creator_id`, `author_id`, `see_also`, `object_match_field`…)

A multi-valued slot MUST be serialised as a JSON array, the items of which are individual values represented according to the rules above.

A multi-valued slot that contains a single value MUST nevertheless be serialised as a one-element array. Contrary to the [SSSOM/TSV](spec-formats-tsv.md#multi-valued-slots-with-a-single-value) format, the SSSOM/JSON format does not permit the scalar shortcut for multi-valued slots with a single value (but see [Multi-valued slots serialised as scalars](#multi-valued-slots-serialised-as-scalars)).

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

A `Mapping` object MUST only contain slots of the [`Mapping` class](Mapping.md) and extension slots (see [Non-standard slots](#non-standard-slots)). It MUST NOT contain a `@context` key or a `@type` key.

The order of mappings in the array is not significant: SSSOM/JSON parsers MUST NOT rely on the order of mappings to derive any meaning.

A set with no mappings MAY omit the `mappings` slot entirely. SSSOM/JSON parsers MUST treat an absent `mappings` slot as an empty list of mappings.

#### Literal mappings

A [literal mapping](spec-model.md#literal-mappings) is serialised like any other mapping. When the subject (resp. object) of a mapping is a literal and has no identifier, the `subject_id` (resp. `object_id`) key MUST be omitted from the `Mapping` object. It MUST NOT be serialised as `null` or as an empty string.

When checking whether a `Mapping` object without a `subject_id` (resp. `object_id`) is a valid literal mapping, SSSOM/JSON parsers MUST take into account a `subject_type` (resp. `object_type`) value set on the root object, as if it had been [propagated](spec-model.md#propagation) to the mapping.

### Representation of the `curie_map` slot

In the model, the `curie_map` slot is a multi-valued, inlined slot whose range is the [`Prefix`](Prefix.md) class, the key of which is `prefix_name`. LinkML serialises such a slot as a JSON object whose keys are the keys of the inlined objects. Because the `Prefix` class has only one slot besides its key (`prefix_url`), the [LinkML specification](https://linkml.io/linkml-model/latest/docs/specification/06mapping/) defines three equivalent forms for this object (its “collection forms”):

* the _SimpleDict_ form, where each value is a JSON string containing the IRI prefix:

  ```json
  "curie_map": {
    "FOODON": "http://purl.obolibrary.org/obo/FOODON_"
  }
  ```

* the _CompactDict_ form, where each value is a JSON object with a `prefix_url` key:

  ```json
  "curie_map": {
    "FOODON": {"prefix_url": "http://purl.obolibrary.org/obo/FOODON_"}
  }
  ```

* the _ExpandedDict_ form, where each value is a JSON object that also repeats the key in a `prefix_name` key:

  ```json
  "curie_map": {
    "FOODON": {"prefix_name": "FOODON", "prefix_url": "http://purl.obolibrary.org/obo/FOODON_"}
  }
  ```

SSSOM/JSON writers SHOULD use the SimpleDict form, which is the form the LinkML specification derives for this slot and the form used for the `curie_map` in the [metadata block](spec-formats-tsv.md#metadata-block) of a SSSOM/TSV file. They MAY use one of the two other forms. A single `curie_map` MAY mix forms across entries, but writers SHOULD NOT do so.

SSSOM/JSON parsers MUST accept all three forms. In the ExpandedDict form, parsers MUST reject the file if the value of a `prefix_name` key differs from the key of the entry.

SSSOM/JSON writers MUST NOT serialise the `curie_map` slot as a JSON array.

Prefix names are case-sensitive. A CURIE `ORCID:0000-0002-7356-1779` uses the `ORCID` prefix name, which is distinct from `orcid`.

> Non-normative note:
>
> The LinkML JSON dumper of linkml-runtime (1.12.1) writes the ExpandedDict form. The LinkML JSON loader, and the JSON Schema generated from the model, accept all three forms.

### Representation of the `extension_definitions` slot

The `extension_definitions` slot of a `MappingSet` MUST be serialised as a JSON array. Each item in that array MUST be a JSON object containing the slots of the corresponding [`ExtensionDefinition`](ExtensionDefinition.md) instance (`slot_name`, and optionally `property` and `type_hint`), with the rules and restrictions described in the [data model documentation](spec-model.md#non-standard-slots). This is the same structure as the `extension_definitions` in the [metadata block](spec-formats-tsv.md#metadata-block) of a SSSOM/TSV file.

> Non-normative note:
>
> The `ExtensionDefinition` class has no key in the model, so LinkML only defines a list form for this slot. A JSON object keyed by `slot_name` is not valid.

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

All identifiers in a SSSOM/JSON file, that is, all the values of slots typed as [EntityReference](EntityReference.md) and the `property` and `type_hint` values of extension definitions (all based on the LinkML type [`linkml:Uriorcurie`](https://w3id.org/linkml/Uriorcurie)), MAY be serialised either as CURIEs or as full-length IRIs. SSSOM/JSON parsers MUST accept both forms.

SSSOM/JSON parsers MUST tell the two forms apart as follows:

1. If the identifier contains the character sequence `://`, it is a full-length IRI. If it is not an absolute IRI as defined by [RFC 3987](https://datatracker.ietf.org/doc/html/rfc3987), parsers MUST reject the file.
2. Otherwise, the identifier is a CURIE. As stated in the description of the model ([Identifiers section](spec-model.md#identifiers)), its prefix name MUST be declared in the `curie_map` slot of the mapping set object, unless it is a “built-in” prefix (in which case it MAY be omitted). SSSOM/JSON parsers MUST reject a file with undeclared, non-built-in prefix names.

As a consequence, an IRI that does not contain `://` (for example `urn:uuid:6e8bc430-9c3a-11d9-9669-0800200c9a66` or `mailto:alice@example.org`) cannot be written as a full-length IRI: it MUST be written as a CURIE with a suitable prefix declaration (for example, a `uuid` prefix name declared as `urn:uuid:`), as it would have to be in SSSOM/TSV. Likewise, an identifier whose CURIE form would contain `://` after the prefix name MUST be written as a full-length IRI.

A SSSOM/JSON writer SHOULD favour the CURIE form whenever a prefix is available in the `curie_map` of the set or among the built-in prefixes, in order to keep the file compact and to ease conversion to other SSSOM formats (notably [SSSOM/TSV](spec-formats-tsv.md), which mandates CURIEs).

> Non-normative note:
>
> This is the rule that LinkML itself applies when it turns a `uriorcurie` value into an IRI. Under this rule, a CURIE with an undeclared prefix name is always detected, including a CURIE such as `ORCID:0000-0002-7356-1779` whose prefix name happens to be a valid IRI scheme.


## Type designator

The root object MAY contain a `@type` key whose value MUST be the string `"MappingSet"`. This is the type designator that the LinkML JSON dumper adds to the root object by default.

SSSOM/JSON parsers MUST accept files with or without a `@type` key, and MUST ignore its value.

SSSOM/JSON writers MUST NOT write a `@type` key anywhere else than in the root object.


## Non-standard slots

If an implementation does not support [non-standard slots](spec-model.md#non-standard-slots), then:

* a SSSOM/JSON reader MUST discard any unknown key in the root object (other than the special `@type` and `@context` keys), and any unknown key in any `Mapping` object;
* a SSSOM/JSON writer MUST NOT write any unknown key in the root object or in any `Mapping` object.

### Support for defined extensions

This section applies to implementations that support defined extensions.

A SSSOM/JSON reader MUST check the validity of the extension definitions listed in the `extension_definitions` slot, with the same rules as defined in the corresponding [SSSOM/TSV section](spec-formats-tsv.md#support-for-defined-extensions), except that the `property` and `type_hint` values MAY be full-length IRIs as well as CURIEs (see [Identifiers](#identifiers)).

A SSSOM/JSON reader MUST, upon encountering a non-standard key in the root object or in a `Mapping` object, check that the key matches the `slot_name` of one of the extension definitions listed in the mapping set’s `extension_definitions` slot. If there is no match, the non-standard slot MUST be discarded.

An extension slot MUST be serialised using its `slot_name` as the JSON key, in the root object (for an extension slot of the mapping set) or in a `Mapping` object (for an extension slot of a mapping). The value of the extension MUST be serialised according to the `type_hint` of the corresponding extension definition, after expansion of that `type_hint` into a full-length IRI:

* if the `type_hint` is `https://w3id.org/linkml/Uriorcurie`, the value MUST be a JSON string containing either a CURIE (resolvable using the set’s `curie_map`) or a full-length IRI, as described in the [Identifiers](#identifiers) section;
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

A SSSOM/JSON file MAY contain a `@context` key in its root object, whose value is a [JSON-LD 1.1](https://www.w3.org/TR/json-ld11/) context, or the IRI of such a context, that maps SSSOM slot names to their RDF properties. A SSSOM/JSON file with such a key is also a JSON-LD document. This is what the LinkML JSON dumper writes when it is given a context. When a SSSOM/JSON file contains a `@context` key, it is RECOMMENDED to use the filename extension `.sssom.jsonld` instead of `.sssom.json`.

The `@context` key is the only JSON-LD feature that SSSOM/JSON permits, besides the `@type` key described in the [Type designator](#type-designator) section. In particular:

* a `@context` key MUST NOT appear anywhere else than in the root object (no embedded contexts in `Mapping` objects or elsewhere);
* the context MUST NOT be used to rename slots: every key of the root object and of the `Mapping` objects MUST still be a slot name as defined in the [Representation of slots](#sssom-slots) section, whatever the context says;
* no other JSON-LD keyword (e.g. `@id`, `@graph`, `@value`, `@list`, `@set`) MAY be used as a key anywhere in the file.

A SSSOM/JSON parser MUST NOT require the presence of a `@context` key, and MUST interpret the file according to the rules of this specification only. It MUST NOT apply JSON-LD processing (such as expansion or compaction) to the file before interpreting it, and MUST ignore the content of the `@context` key, except as allowed in the [Prefix declarations in the JSON-LD context](#prefix-declarations-in-the-json-ld-context) section.

A writer that includes a `@context` MUST still serialise the `curie_map` slot, as described in the [Representation of the `curie_map` slot](#representation-of-the-curie_map-slot) section. It MAY additionally copy the prefix declarations of the `curie_map` into the `@context`.

> Non-normative notes:
>
> 1. Turning a SSSOM/JSON file into RDF with a generic JSON-LD processor does _not_ produce the [SSSOM/RDF](spec-formats-rdf.md) graph of the same set. In the context generated from the LinkML model (`gen-jsonld-context`), `EntityReference` slots are declared with `"@type": "rdfs:Resource"` rather than `"@type": "@id"`, so CURIEs and IRIs become typed literals instead of RDF resources; enumeration values that have a `meaning` (e.g. `"owl class"`) become string literals instead of IRIs; and the `curie_map` is turned into triples, which SSSOM/RDF forbids. Implementations that need a SSSOM/RDF graph should use a SSSOM-aware converter rather than a generic JSON-LD processor.
> 2. Prefix declarations copied into a JSON-LD context are mostly inert. JSON-LD 1.1 only uses a term as a prefix for compact IRIs if its IRI ends with a gen-delim character such as `/` or `#`, or if it is declared with `"@prefix": true`. A declaration such as `"FOODON": "http://purl.obolibrary.org/obo/FOODON_"` is therefore not used by a JSON-LD processor to expand `FOODON:00002473`. This is why the `curie_map` slot, not the context, is the place where prefixes are declared.


## Correspondence with SSSOM/TSV

A SSSOM/JSON file and a SSSOM/TSV file represent the same mapping set when the following rules hold. Implementations converting from one format to the other MUST follow them.

* The root object, without its `mappings`, `@type`, and `@context` keys, is the JSON form of the YAML [metadata block](spec-formats-tsv.md#metadata-block): same keys, same nesting, same values (with the `curie_map` in the SimpleDict form).
* Each object in the `mappings` array corresponds to one row of the [mappings block](spec-formats-tsv.md#mappings-block), and each key of that object to the column of the same name. A slot absent from the object corresponds to an empty cell.
* A multi-valued slot serialised as a JSON array of _n_ items corresponds to a cell made of the _n_ values separated by `|` characters (with the escaping rules of [SSSOM/TSV](spec-formats-tsv.md#multi-valued-slots)).
* A JSON number or a JSON boolean (for `linkml:double` slots and typed extension slots) corresponds to a cell containing the same value in lexical form. For example, `0.95` corresponds to the cell `0.95`, `1.0` to the cell `1` or `1.0`, and `true` to the cell `true`.
* Identifiers serialised as full-length IRIs in SSSOM/JSON MUST be contracted into CURIEs when converting to SSSOM/TSV, which requires a suitable declaration in the `curie_map` (see the [Identifiers](spec-formats-tsv.md#identifiers) section of the SSSOM/TSV specification). A set that contains an IRI that cannot be contracted cannot be converted to SSSOM/TSV.


## Minimum requirements for readers and writers

This section summarises the rules above.

A conforming SSSOM/JSON writer:

1. writes a single JSON object, encoded in UTF-8 without a byte order mark;
2. uses the slot names of the data model as keys, and serialises the mappings of the set in the `mappings` array;
3. serialises every slot value with the JSON type given in [Representation of slot values](#representation-of-slot-values), every multi-valued slot as an array, and every enumeration value as its textual value;
4. never writes `null`, empty strings, empty arrays, or empty objects;
5. declares in the `curie_map` every non-built-in prefix name used in CURIEs in the set, in one of the three dictionary forms (preferably the SimpleDict form), and serialises `extension_definitions` as an array;
6. writes `@context` and `@type` only as allowed in the [JSON-LD](#json-ld) and [Type designator](#type-designator) sections, and no other JSON-LD keyword.

A conforming SSSOM/JSON reader:

1. accepts files with or without `@type` and `@context`, and does not use JSON-LD processing to interpret them;
2. accepts the `curie_map` in the SimpleDict, CompactDict, and ExpandedDict forms;
3. accepts identifiers as CURIEs or as full-length IRIs, tells them apart as described in [Identifiers](#identifiers), expands CURIEs using the `curie_map` and the built-in prefixes, and rejects CURIEs with undeclared prefix names;
4. treats `null` values, empty strings, empty arrays, and empty objects as absent;
5. handles non-standard slots as described in the [Non-standard slots](#non-standard-slots) section (at least by discarding them);
6. if it supports propagation, propagates the condensed slots of the root object down to the mappings;
7. accepts literal mappings without `subject_id` or `object_id` when the corresponding type, on the mapping or on the root object, is `rdfs literal`.


## JSON Schema

> This section is non-normative.

A [JSON Schema](https://json-schema.org/) generated from the LinkML model with `gen-json-schema` is available in the repository (`project/jsonschema/sssom_schema.schema.json`). Its `MappingSet` definition (`#/$defs/MappingSet`) can be used to check the structure of a SSSOM/JSON file. The root of that schema is not tied to any class, so a validator must be pointed at `#/$defs/MappingSet` (or the schema must be generated with `--top-class "mapping set"`). Alternatively, `linkml validate -s sssom_schema.yaml -C "mapping set" FILE.json` validates against the same JSON Schema.

The JSON Schema has the following limits:

* it does not allow the `@type` and `@context` keys, so these must be removed from the file before validation (`linkml validate` accepts them);
* it does not allow extension slots, so these must be removed from the file before validation;
* it checks the rules on literal mappings only on the propagated form: a `Mapping` object without a `subject_id` is accepted only if the `Mapping` object itself has a `subject_type` of `rdfs literal`, so a set where `subject_type` is condensed on the root object must be propagated before validation;
* it does not check that identifiers are valid CURIEs or IRIs, nor that the prefix names used in CURIEs are declared;
* it allows `null` values and empty strings, which writers must not produce.

This specification, not the JSON Schema, is the reference for the SSSOM/JSON format.


## Rules beyond the LinkML JSON form

> This section is non-normative. It summarises the rules of this specification that a LinkML JSON loader, a LinkML JSON dumper, and the generated JSON Schema do not cover, so that an implementation that relies on LinkML knows what it has to add.

The following parts of SSSOM/JSON are handled by LinkML (checked with linkml and linkml-runtime 1.12.1): slot names as keys, the JSON types of slot values (strings, numbers, dates as `YYYY-MM-DD`, enumeration values as text), arrays for multi-valued slots (with the scalar form accepted on reading), the three dictionary forms of the `curie_map` (including the check of `prefix_name` against the key), `extension_definitions` as an array, `null` treated as absent, empty arrays and objects not written, the root `@type` key (written by the dumper, ignored by the loader), and a root `@context` (written by the dumper if given a context, ignored by the loader).

The rest is SSSOM-specific:

1. **Extension slots.** The `mapping set` and `mapping` classes are closed in the LinkML model, so the LinkML loader rejects unknown keys (linkml-runtime raises a `TypeError`) and the JSON Schema rejects them (`additionalProperties: false`). A reader has to set aside the non-standard keys before loading, match them against the `extension_definitions`, and convert their values according to the `type_hint`; a writer has to add them after dumping. See [Non-standard slots](#non-standard-slots).
2. **CURIE expansion and contraction.** LinkML stores `uriorcurie` values as they are written and never uses the `curie_map` of the data: to LinkML, the `curie_map` is just another slot. When LinkML itself expands CURIEs (e.g. to produce RDF), it uses the prefixes of the schema, including the `obo_context` and `semweb_context` maps listed in the `default_curi_maps` of the SSSOM schema, and not those of the set. A reader has to build a prefix map from the `curie_map` and the built-in prefixes, check that every CURIE uses a declared prefix, and expand CURIEs where IRIs are needed; a writer that holds IRIs has to contract them. See [Identifiers](#identifiers).
3. **Propagation and condensation.** These are SSSOM operations on top of the model. See [Propagation and condensation](#propagation-and-condensation). A consequence is that the literal mapping rules of the model, as compiled into the JSON Schema, only work on the propagated form (see [Literal mappings](#literal-mappings)).
4. **Empty strings.** The LinkML dumper writes, and the loader keeps, an empty string value. SSSOM writers must not write one, and SSSOM readers treat one as absent. See [Empty values](#empty-values).
5. **The form of the `curie_map` written.** The LinkML dumper writes the ExpandedDict form; SSSOM recommends the SimpleDict form, which is also the form required in the canonical format. A writer that wants the SimpleDict form has to convert the `curie_map` after dumping (LinkML's own normaliser, `linkml validate --fix`, fails on the SSSOM schema in linkml 1.12.1).
6. **The canonical format.** The canonical content (condensation, sorting of the mappings, removal of unused prefixes, rounding of floating point values) is SSSOM-specific, and LinkML has no canonical JSON serialisation (proposed in [this LinkML issue](https://github.com/linkml/linkml/issues/RFC8785-ISSUE)). The LinkML dumper writes the keys in the order of the Python class fields (required slots first) and floats as Python does (e.g. `1.0` or `1e-05`). See [Canonical SSSOM/JSON format](#canonical-sssomjson-format).
7. **Compatibility rules.** Prefixes read from the `@context`, and the renaming of pre-1.0 slots (which the LinkML loader rejects as unknown keys), have to be done before loading. See the two compatibility sections below.

In short, a reader that uses LinkML (1) parses the JSON, (2) takes out `@context` (keeping its prefixes only for the compatibility rule) and the extension slots, (3) passes the rest to the LinkML loader, (4) builds the prefix map from the `curie_map` and checks or expands the CURIEs, and (5) propagates. A writer (1) condenses, (2) dumps with the LinkML dumper, (3) converts the `curie_map` to the SimpleDict form and removes empty strings, (4) adds the extension slots, and, for the canonical format, (5) sorts the mappings, rounds floats, and writes the result with RFC 8785 member order, numbers, and strings, pretty printed.


## Compatibility with previous versions of the specification

The pre-1.0 compatibility rules defined for the [SSSOM/TSV](spec-formats-tsv.md#compatibility-with-pre-10-versions) format apply to SSSOM/JSON as well. In particular, SSSOM/JSON parsers supporting pre-1.0 versions MUST silently transform `match_type`, `match_term_type`, `semantic_similarity_score`, and `semantic_similarity_measure` keys according to the rules defined in that section.


## Compatibility with pre-standard JSON representations

The present specification of the SSSOM/JSON format differs from what some implementations of SSSOM have been producing before the format was formally specified.

In the name of backward compatibility, implementations MAY support the alternative rules described in the following subsections when deserialising from JSON.

Implementations MUST NOT follow these rules when serialising to JSON.

### Prefix declarations in the JSON-LD context

Implementations SHOULD accept a file that has no `curie_map` slot but a `@context` key whose value is a JSON object. In that case, each entry of the context whose key is a valid prefix name (not starting with `@`) and whose value is a JSON string MUST be treated as if it had been declared in the `curie_map`. Other entries of the context MUST be ignored.

> Non-normative note:
>
> This is how sssom-py (up to at least version 0.4.23) writes prefix declarations: it writes no `curie_map` slot, and puts the prefixes in the `@context` instead, next to the term definitions of the SSSOM JSON-LD context. All SSSOM/JSON files written by sssom-py so far depend on this rule.

### Multi-valued slots serialised as scalars

Implementations MAY accept a multi-valued slot serialised as a scalar value rather than as a one-element array. When this alternative form is encountered, the parser MUST treat the scalar as a one-element array.

> Non-normative note:
>
> The LinkML JSON loader does this. The LinkML specification counts it as a “repair” normalisation, which parsers MAY perform.


## Canonical SSSOM/JSON format

This section defines a “canonical” variant of the SSSOM/JSON format, which has stricter serialisation rules. The purpose of the canonical SSSOM/JSON format is to minimise differences across SSSOM/JSON files that would be induced by small diverging behaviours between different SSSOM/JSON implementations.

The rules in this section apply to SSSOM/JSON writers only. SSSOM/JSON writers SHOULD write files in the canonical format, but SSSOM/JSON readers MUST NOT reject a file solely because it does not follow the canonical rules.

A canonical SSSOM/JSON file is obtained in two steps: the mapping set is first brought into a canonical _content_ (rules on the model, which are SSSOM rules), then that content is written with a canonical _serialisation_, which is the JSON Canonicalization Scheme of [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785) with pretty printing.

### Rules for the content

Before serialising a set, a canonical SSSOM/JSON writer:

* MUST NOT write a `@type` key or a `@context` key;
* MUST NOT write any slot with an empty value (see [Empty values](#empty-values));
* MUST write the `curie_map` in the SimpleDict form;
* MUST NOT include in the `curie_map` the prefix names that are considered “built-in”;
* MUST NOT include in the `curie_map` any prefix name that is not used anywhere in the set;
* MUST serialise identifiers as CURIEs whenever the `curie_map` or the built-in prefixes allow it;
* MUST condense the propagatable slots whenever possible, as described in the [Condensation](spec-model.md#condensation) section;
* MUST round floating point values to at most three digits after the decimal point, rounding the last digit to the nearest neighbour (rounding up if both neighbours are equidistant), as a canonical SSSOM/TSV writer does;
* MUST sort the mappings in the same order as a canonical SSSOM/TSV writer would sort the rows of the same set (see [Rules for the mappings block](spec-formats-tsv.md#rules-for-the-mappings-block)).

In addition, if [extension slots](spec-model.md#non-standard-slots) are supported, the writer:

* MUST sort the extension definitions on their `property` value;
* MUST NOT include an extension definition if the corresponding extension is not used anywhere in the set.

### Rules for the serialisation

A canonical SSSOM/JSON writer MUST follow RFC 8785 for:

* the order of object members: the members of every object are sorted on their keys, comparing the keys as arrays of UTF-16 code units ([RFC 8785 §3.2.3](https://www.rfc-editor.org/rfc/rfc8785#section-3.2.3)). For keys made of ASCII characters only, such as the SSSOM slot names, this is the same as sorting them on their Unicode code points;
* the serialisation of numbers, which is the one of ECMAScript ([RFC 8785 §3.2.2.3](https://www.rfc-editor.org/rfc/rfc8785#section-3.2.2.3)): for example, `0.95` is written `0.95`, and `1.0` is written `1`;
* the serialisation of strings ([RFC 8785 §3.2.2.2](https://www.rfc-editor.org/rfc/rfc8785#section-3.2.2.2)): only `"`, `\`, and the characters U+0000 to U+001F are escaped, using `\b`, `\t`, `\n`, `\f`, `\r`, `\"`, and `\\` where they exist and `\u00xx` (lowercase hexadecimal) otherwise; all other characters, including those above U+007F, are written as they are.

Instead of the RFC 8785 rule that no whitespace is written between tokens, a canonical SSSOM/JSON writer MUST pretty print the file as follows:

* two-space indentation, with one nesting level per indent;
* each member of an object and each element of an array on its own line;
* a single space character (U+0020) after the colon (`:`) that follows a key, and no space before it;
* empty arrays and empty objects written as `[]` and `{}`;
* UTF-8 encoding, without escaping non-ASCII characters;
* line breaks made of only the U+000A character (no U+000D), and a single line break at the end of the file.

A canonical SSSOM/JSON file is therefore not byte-identical to the RFC 8785 serialisation of the same document. Removing all the whitespace outside string values from a canonical SSSOM/JSON file gives its RFC 8785 serialisation.

> Non-normative notes:
>
> 1. As a consequence of the member order, the `mappings` slot is not necessarily the last key of the root object, and extension slots are sorted among the standard slots on their `slot_name`.
> 2. In Python, `json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n"` gives the canonical serialisation of a set in canonical content, except for numbers: Python writes `1.0` where RFC 8785 writes `1`. The [`rfc8785`](https://pypi.org/project/rfc8785/) package on PyPI serialises numbers (and strings) as RFC 8785 requires.
> 3. LinkML has no canonical JSON output yet. Adding one, with the pretty printed variant used here, is proposed in [this LinkML issue](https://github.com/linkml/linkml/issues/RFC8785-ISSUE).


## Examples

> This section is non-normative.

### A complete mapping set

Considering the following set in the SSSOM/TSV format:

```
#sssom_version: "1.1"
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
  "creator_id": [
    "ORCID:0000-0002-7356-1779"
  ],
  "curie_map": {
    "EXT": "https://example.org/properties/",
    "FOODON": "http://purl.obolibrary.org/obo/FOODON_",
    "KF_FOOD": "https://kewl-foodie.inc/food/",
    "ORCID": "https://orcid.org/"
  },
  "extension_definitions": [
    {
      "property": "EXT:isFooable",
      "slot_name": "ext_fooable",
      "type_hint": "xsd:boolean"
    }
  ],
  "license": "https://creativecommons.org/licenses/by/4.0/",
  "mapping_date": "2025-07-14",
  "mapping_set_description": "Manually curated alignment of KEWL FOODIE INC internal food and nutrition database with Food Ontology (FOODON).",
  "mapping_set_id": "https://example.org/sample-set",
  "mappings": [
    {
      "author_id": [
        "ORCID:0000-0002-7356-1779"
      ],
      "confidence": 0.95,
      "ext_fooable": true,
      "mapping_justification": "semapv:ManualMappingCuration",
      "object_id": "FOODON:00002473",
      "object_label": "apple (whole)",
      "predicate_id": "skos:exactMatch",
      "subject_id": "KF_FOOD:F001",
      "subject_label": "apple"
    },
    {
      "author_id": [
        "ORCID:0000-0002-7356-1779",
        "ORCID:0000-0002-6095-8718"
      ],
      "confidence": 1,
      "ext_fooable": false,
      "mapping_justification": "semapv:ManualMappingCuration",
      "object_id": "FOODON:00003348",
      "object_label": "Gala apple (whole)",
      "predicate_id": "skos:exactMatch",
      "subject_id": "KF_FOOD:F002",
      "subject_label": "gala"
    }
  ],
  "object_type": "owl class",
  "sssom_version": "1.1",
  "subject_type": "owl class"
}
```

Note that (1) the `ORCID` prefix name is declared in the `curie_map` because it is not built-in, while the built-in `skos`, `semapv`, and `xsd` prefixes are not declared, (2) `creator_id` and `author_id` are arrays even when they have only one value, (3) `subject_type`, `object_type`, and `mapping_date` are condensed on the root object, (4) the `ext_fooable` values are JSON booleans, as indicated by the `type_hint` of the extension definition, (5) the keys of every object are sorted, so the `ext_fooable` extension slot sits among the standard slots and `mappings` is not the last key, and (6) the confidence of the second mapping is written `1`, as RFC 8785 writes the number 1.0.

Without the two `ext_fooable` keys, this document validates against the generated JSON Schema, and the LinkML JSON loader reads it. The loader reads the confidence `1` as the double 1.0. Dumping the loaded object again with the LinkML JSON dumper gives the same values, with the keys in another order, `1.0` instead of `1`, a `"@type": "MappingSet"` key, and the `curie_map` in the ExpandedDict form:

```json
"curie_map": {
  "EXT": {
    "prefix_name": "EXT",
    "prefix_url": "https://example.org/properties/"
  },
  "FOODON": {
    "prefix_name": "FOODON",
    "prefix_url": "http://purl.obolibrary.org/obo/FOODON_"
  },
  ...
}
```

That output is also valid SSSOM/JSON, though not canonical.

### A literal mapping set with full-length IRIs

The following set, in canonical SSSOM/JSON, maps two literal strings to a MONDO class. The object is given as a full-length IRI, so the set needs no `curie_map`: `skos` and `semapv` are built-in prefixes.

```json
{
  "license": "https://creativecommons.org/publicdomain/zero/1.0/",
  "mapping_set_id": "https://example.org/literal-set",
  "mappings": [
    {
      "mapping_justification": "semapv:LexicalMatching",
      "object_id": "http://purl.obolibrary.org/obo/MONDO_0005044",
      "object_label": "hypertensive disorder",
      "predicate_id": "skos:exactMatch",
      "subject_label": "Bluthochdruck"
    },
    {
      "mapping_justification": "semapv:LexicalMatching",
      "object_id": "http://purl.obolibrary.org/obo/MONDO_0005044",
      "object_label": "hypertensive disorder",
      "predicate_id": "skos:exactMatch",
      "subject_label": "high blood pressure"
    }
  ],
  "subject_type": "rdfs literal"
}
```

The mappings have no `subject_id`. They are valid literal mappings because the `subject_type` of the set, propagated to each mapping, is `rdfs literal`. The generated JSON Schema rejects this document as it is, and accepts it once `subject_type` is propagated to the mappings (see [JSON Schema](#json-schema)). To convert this set to SSSOM/TSV, the IRIs must be contracted into CURIEs, which requires adding a prefix declaration such as `MONDO: http://purl.obolibrary.org/obo/MONDO_` to the `curie_map`.

### Invalid examples

Illegal case 1: a multi-valued slot is serialised as a scalar. (Parsers MAY accept it under the [compatibility rules](#multi-valued-slots-serialised-as-scalars).)

```json
{
  "mapping_set_id": "https://example.org/sample-set",
  "license": "https://creativecommons.org/licenses/by/4.0/",
  "curie_map": {
    "orcid": "https://orcid.org/"
  },
  "creator_id": "orcid:0000-0002-7356-1779"
}
```

Illegal case 2: a CURIE uses a prefix name (`ORCID`) that is not declared in the `curie_map` and is not built-in. The value contains no `://`, so it is a CURIE, and the file must be rejected. The JSON Schema and the LinkML loader both accept this file: the check is SSSOM-specific.

```json
{
  "mapping_set_id": "https://example.org/sample-set",
  "license": "https://creativecommons.org/licenses/by/4.0/",
  "curie_map": {
    "FOODON": "http://purl.obolibrary.org/obo/FOODON_"
  },
  "creator_id": [
    "ORCID:0000-0002-7356-1779"
  ],
  "mappings": [
    {
      "subject_id": "FOODON:00002473",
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

Illegal case 4: in the ExpandedDict form of the `curie_map`, the `prefix_name` differs from the key of the entry.

```json
{
  "mapping_set_id": "https://example.org/sample-set",
  "license": "https://creativecommons.org/licenses/by/4.0/",
  "curie_map": {
    "FOODON": {
      "prefix_name": "FOOD",
      "prefix_url": "http://purl.obolibrary.org/obo/FOODON_"
    }
  }
}
```

Illegal case 5: the context is used to rename a slot, and an embedded context appears in a mapping.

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
