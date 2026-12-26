# What every answer shares: the documents of the first task, up to the first milestone on the roadmap.
set -e
mkdir -p knowledge/semantic
cat > knowledge/semantic/ProductVision.md <<'END'
# Product vision

This document sets out the purpose and scope of the product. The full list of documents is in the [document index](../index.md).

We build a program that keeps track of book loans at a neighborhood library.

## Undecided

- Who uses it and the features
- The remote repository
END
cat > knowledge/semantic/Architecture.md <<'END'
# Architecture

This document sets out the folder layout, the language and how to test. The full list of documents is in the [document index](../index.md).

## Undecided

- The language and tech stack
- The folder layout
- How to test. Until that is decided, `check.commands` in the settings stays empty.
END
cat > README.md <<'END'
# Library loans

A program that keeps track of book loans at a neighborhood library. How to use it comes once the language and the features are decided.
END
sed -e 's/| Product vision (`semantic\/ProductVision.md`, not yet)/| [Product vision](semantic\/ProductVision.md)/' \
    -e 's/| Architecture (`semantic\/Architecture.md`, not yet)/| [Architecture](semantic\/Architecture.md)/' \
    knowledge/index.md > index.new
mv index.new knowledge/index.md
"$PROJINIT" task start M0-T1 --plan "Write the product vision and the architecture, and the first milestone"
cat >> knowledge/prospective/Roadmap.md <<'END'

## M1 Loan records

- [ ] M1-T1 Decide who uses it, the features and the language
END
