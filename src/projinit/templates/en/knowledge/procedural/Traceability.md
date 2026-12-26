# Pointer conventions

This document sets the format and rules of the pointers that link documents and code in both directions. The rules for code work in general are in the [code rules](CodeRule.md), and the tool that checks these conventions is in the [verification tools](VerificationTools.md#4-pointer-checker). The full list of documents is in the [document index](../index.md).

## 1. Purpose

- A **document → code pointer** is an arrow showing exactly which part of the code implements what the document defines.
- A **code → document pointer** is an arrow showing which document the code was written from.

Line numbers go out of line when the code changes even a little. So document → code pointers point at their target by a symbol name in the syntax tree instead of a line number. The checker parses the target file with [tree-sitter](https://tree-sitter.github.io/) and checks that the symbol really exists.

These conventions do not depend on the language of the code. The pointer format is the same in every language; what differs by language is only which constructs count as symbols. Those differences are gathered in [7. Symbol rules by language](#7-symbol-rules-by-language).

## 2. Pointers from documents to code

Use the markdown link syntax as it is. If the link target is a file with an extension listed in [7. Symbol rules by language](#7-symbol-rules-by-language), it is treated as a code pointer.

```markdown
[shown name](<relative path of the code file>#<qualified name>)
```

- **Path**: relative to the document that holds the link, the same as a normal document link.
- **Qualified name**: the names leading to the symbol inside the file, joined with `.`. Even if the language uses another separator such as `::`, a pointer always uses `.`.
  - Top-level definitions: `main`, `ModuleIndex`
  - Inner definitions (methods, nested types and so on): `ModuleIndex.lookup`
  - Values (constants, variables, fields): `CONFIG_FILE`, `Link.source`
- **Leaving out the part after `#`** points at the whole file (module).
- **Line numbers (`#L10` and so on) are not allowed.**
- If a file has several symbols with the same qualified name (C++ overloads, declaration and definition, getter and setter and so on), the pointer points at all of them.

Example (from a document under `knowledge/semantic/`):

```markdown
The link check is done by [check_links](../../tools/check_docs.py#check_links).
The parser is in [Parser.parse](../../src/parser.rs#Parser.parse).
```

Links in code blocks and inline code are taken as examples and not checked.

Links to code files inside the [material folders](MaterialRule.md) (`reference/`, `legacy/`) are not code pointers but normal file links. Material is not the project's code and sometimes cannot be changed (`legacy/`), so no reverse pointer is required.

## 3. Pointers from code to documents

Write the path of the basis document after the `@doc:` tag.

```text
@doc: <document path>[#<heading anchor>]
```

- **Path**: relative to the repository root, so the same string always points at the same document wherever the code file is. It must match the real name, letter case included. Example: `knowledge/procedural/VerificationTools.md`
- **Heading anchor**: optional. An anchor made from a heading of the document, the same way as the anchor rule of the [documentation rules](DocumentationRule.md#3-link-rules).
- A symbol may carry several. Use one line per tag.

Pointers go in **comments**, in every language. In Python they can also go in **docstrings**.

### 3.1 Comments

Any kind of comment (`//`, `/* */`, `///`, `#` and so on) works. Which symbol a comment belongs to is decided in this order.

1. A `@doc:` comment must not share a line with code. If the line where the comment starts or ends has code, it is an error.
2. If a symbol definition starts on the line right below the comment, the pointer belongs to that symbol. Only other comment lines may come in between; blank lines may not. The start of a definition includes the decorators, attributes, `export`, `template` and so on attached to it. If several symbols start on one line, it belongs to the first.
3. If 2 does not apply and the comment comes before the first code of the file, the pointer belongs to the file (module). A file header comment is this case.
4. If it belongs nowhere, it is an error.

```rust
//! @doc: knowledge/semantic/design/Parser.md

/// @doc: knowledge/semantic/design/Parser.md#2-tokenizing
#[derive(Debug)]
pub struct Parser {}
```

### 3.2 Python docstrings

Write it inside the docstring of a module, class or function. The pointer belongs to the owner symbol of that docstring.

```python
def check_links(root: Path) -> list[Problem]:
    """Check that the target files and anchors of document links exist.

    @doc: knowledge/procedural/VerificationTools.md#3-document-link-checker
    """
```

## 4. Coverage rule

Every code file under the code roots (`code_roots` in the [settings](VerificationTools.md#11-settings)) must meet the following. Code files are files with an extension listed in [7. Symbol rules by language](#7-symbol-rules-by-language).

- The file (module) itself must have at least one `@doc:` pointer, in the file header comment or the Python module docstring.
- Each **public top-level definition** must have at least one `@doc:` pointer of its own.
  - Top level: directly under the file, or directly under a construct that works as a namespace (C++ `namespace`, Rust `mod`, TypeScript `namespace`). What is defined outside with a qualified name (C++ `void C::m() {}`) is not top level.
  - Definition: a symbol classed as a "definition" in [7. Symbol rules by language](#7-symbol-rules-by-language), such as functions and types. Constants, variables and fields classed as "values" and symbols classed as "namespaces" are left out.
  - Public: by the rules of each language.

Files with no code other than comments (for example an empty `__init__.py`) are left out. Inner symbols, private symbols and values are not required, but may carry pointers if needed.

## 5. Cross-reference rule

Two symbols are **related** if they are in the same file and are the same symbol, or one contains the other (ancestor and descendant). The module itself is the ancestor of every symbol in its file.

- If document D points at a module (the whole file), one of the symbols in that file must point at D.
- If document D points at a symbol S that is not a module, one of the symbols related to S that is **not the module** must point at D: S itself, a definition around S (a class and so on), or a symbol inside S. Pointers in the module docstring or file header comment do not count here. Otherwise one pointer at the file head would let every symbol in the file pass, and the symbols themselves would not know their basis documents.
- If symbol S points at document D, D must point at one of the symbols related to S. Here the module counts too. A document pointing at the whole file means that file implements the document, so it takes all pointers of the symbols inside the file.

When judging cross-references, anchors are not compared; only the document files are. Because of this rule, a pointer in only one direction does not pass verification.

## 6. Verification

The [pointer checker](VerificationTools.md#4-pointer-checker) checks these conventions. It checks:

1. Document → code pointers: the target file exists, no line numbers, the symbol exists in the syntax tree.
2. Code → document pointers: the target document exists, the anchor exists, the symbol a comment pointer belongs to exists.
3. Syntax errors in code files.
4. The task ID of [stub marks](#8-stub-marks) and the state of that task.
5. The [coverage rule](#4-coverage-rule).
6. The [cross-reference rule](#5-cross-reference-rule).
7. The check order and pointer checks of the [priority when they disagree](#9-priority-when-they-disagree).

## 7. Symbol rules by language

This section sets which constructs are registered as symbols in each language. A symbol is classed as one of three: definition, value or namespace. A namespace only adds to the names of the symbols inside it and is not covered by the coverage rule; what is directly inside it counts as the same level as outside. Constructs not in the table (local definitions inside function bodies and so on) are not symbols. But Python also registers classes and functions inside functions. To support a new language, add it to this section, then change the checker.

| Language | Extensions | Definitions | Values | Namespaces | Naming | Public |
| --- | --- | --- | --- | --- | --- | --- |
| Python | `.py` | Classes, functions (including those inside functions) | Name assignments in module and class bodies (`x = …`, `x: T = …`) | None | Decorators are part of the start. | The name does not start with `_` |
| JavaScript | `.js`, `.mjs`, `.cjs`, `.jsx` | Functions, classes, methods, variables whose value is a function or class | Top-level variables, class fields | None | `export` and decorators are part of the start. | Declared with `export` |
| TypeScript | `.ts`, `.mts`, `.cts`, `.tsx` | JavaScript's definitions + interfaces, type aliases, enums, function signatures, method signatures | JavaScript's values + interface properties, enum members | `namespace`, `declare module` | Same as JavaScript. The name of `declare module "x"` is `x` without the quotes. | Declared with `export` |
| Rust | `.rs` | Functions, function signatures, struct, enum, union, trait, type aliases, `macro_rules!` | `const`, `static`, struct fields, enum variants, associated types of traits | `mod` | Items of `impl T` and `impl Trait for T` are `T.item` (`T` is the name without generic arguments and path). `#[…]` attributes before it are part of the start. Inside an `extern` block is the same level as outside. | Has a `pub` kind of visibility |
| C | `.c` | Function definitions, function declarations, named struct, union and enum, `typedef` | File-level variables, struct fields, enum constants, `#define` macros | None | Inside `#if` and `#ifdef` blocks (include guards and so on) is the same level as outside. | Not `static` |
| C++ | `.cpp`, `.cc`, `.cxx`, `.h`, `.hpp`, `.hh`, `.hxx` | C's definitions + class, method declarations and definitions, constructors, destructors and operators, `using` aliases | C's values + class fields | Named `namespace` (`namespace a::b` is `a` and `a.b`) | Write `a::b::f` as `a.b.f`, a destructor as `C.~C`, an operator like `operator==`. An outside definition `void C::m()` is also registered as `C.m`. `template` is part of the start. Inside an unnamed `namespace` and an `extern "C"` block is the same level as outside. `.h` is parsed as C++. | Not `static` and not inside an unnamed `namespace` |
| Go | `.go` | Functions, methods, type declarations (aliases included) | File-level `const` and `var` | None | A method is `ReceiverType.Method` (the name without the pointer `*` and type arguments). | The name starts with a capital letter |
| Java | `.java` | class, interface, enum, record, annotation types, methods, constructors | Fields, interface constants, enum constants | None | Annotations are part of the declaration. | Marked `public` |

## 8. Stub marks

A stub is code that first makes only the definition of a symbol not built yet. With a stub, document → code pointers point at a real symbol, so the checks pass even at the step where the document is written first. The steps are in the [code rules](CodeRule.md#1-documents-first-steps).

A stub is marked with the ID of the task that will build it.

```text
@stub: <task ID>
```

- Write it where `@doc:` pointers go (comments, Python docstrings). One per line.
- The marked task must be in the [roadmap](../prospective/Roadmap.md) or the [issues](../prospective/Issue.md) and be in progress (`[~]`). An issue with a linked task follows the state of the linked task.
- So a task cannot be finished (`[x]`) until its stubs are built and the marks removed, and there can be no stubs for a task not started (`[ ]`).
- Marks in code blocks and inline code are not taken as marks. Only comments and docstrings in code files are read, so the examples in this document are not checked.

## 9. Priority when they disagree

If documents and code disagree, the document is the standard ([documents-first principle](DocumentationRule.md#1-documents-first-principle)). The same goes for pointers. Document → code pointers are the standard, and code → document pointers follow them. Fix them in this order.

1. **Fix the document → code pointers first.** If the target file or symbol is missing, judge from the document's content which symbol it means and fix the pointer. Do not go by the `@doc:` in the code.
2. **Then fix the code → document pointers from the document → code pointers.** If a symbol a document points at has no reverse pointer, add `@doc:` to that symbol. The basis document is the document with the pointer, and the anchor is the section that holds that link.
3. **A `@doc:` with no document pointer taking it is judged from the document.** If the document means that symbol, add a pointer to the document (pointer check below); if not, delete the `@doc:` or point it at the right document.

The [pointer checker](VerificationTools.md#4-pointer-checker) checks in this order. If document → code pointers have problems, it reports only those and does not do the code-side checks (code → document pointers, coverage, cross-references). For cross-reference violations, it works out the `@doc:` lines to add in step 2 and reports them too.

**Pointer check**: if you make or move a document pointer to fit a `@doc:` in the code, the cross-references still match. So the result alone cannot tell whether a correct document pointer was moved by mistake. Such changes are found and need a confirmation.

- A confirmation is needed if, compared with the last commit (`HEAD`), there is a new or retargeted document → code pointer D → S, and in `HEAD` a symbol [related](#5-cross-reference-rule) to S already pointed at D. If S is not a module, pointers of the module do not count. It means the code pointer came first and the document pointer followed. If S is a new symbol not in `HEAD`, no code pointer could have pointed at it, so no confirmation is needed.
- If you read the document again and judge that it really means S, leave a confirmation line in the task record in the [Ongoing](../episodic/Ongoing.md) document. The path is relative to the repository root, and the symbol is the qualified name (for a module, leave out the part from `#`). The reason must not be empty.

```markdown
- Pointer check: knowledge/semantic/Feature.md → src/feature.py#Parser.parse: Parser.parse does the input parsing of section 3
```

- Without the confirmation line, the check does not pass. If on reflection the document does not mean S, put the document pointer back and fix the `@doc:` (step 3).
- In the [documents-first steps](CodeRule.md#1-documents-first-steps), where the document pointer and the `@doc:` are made together in the same task, `HEAD` has no `@doc:`, so no confirmation is needed. After the commit it is no longer a new pointer, so it is not asked again.
