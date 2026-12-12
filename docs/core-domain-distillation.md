# Core Domain Distillation - Tiferet H5

**Status:** Draft - **Domain:** Hierarchical Data Archives
**Companion:** docs/domain-vision.md

## 1. Purpose of this document

The vision statement says what the H5 domain is for. This document says how the domain works: its vocabulary, its behaviors, the rules those behaviors keep, and how the parts relate to each other. It is written for the people who know the domain: scientists, analysts, data stewards, and the experts who design how an application keeps large, typed, long-lived data. Read it before you propose a change to how archives, places, tables, or shapes behave.

Sections of this document are numbered so that other documents can cite a specific claim by its number. This document never cites those other documents back.

Some parts of the domain may be settled in analysis before they are in place. Parts marked **intended** describe how the domain should work, as agreed, and are not yet fully in place. At the time of writing nothing in this document is marked intended: every behavior here describes the domain as it works today, and the directions that analysis has surfaced are collected in 8.3 and Section 10 as open questions, not as agreements.

## 2. The core domain, restated precisely

The core domain of H5 is **the keeping of typed, hierarchical data at addresses, so that it can be written once, read in many ways, checked against its declared shape, and kept compact**.

It has one shape:

> **Place** - **Shape** - **Record** - **Read** - **Keep**

Data is placed at an address in a tree of named places. A table at that address is given a declared shape. Records and facts are written to it. They are read back by address, range, or condition, one at a time or all at once. The archive is then kept compact and honest through indexes, compression, compaction, and shape checks. Throughout, the place, identified by its path, is the unit that carries facts, tables, blocks of numbers, shape stamps, and indexes.

The domain has four axes of variation:

1. **Layout of the places** - which groups an application creates, how deep they go, and what each one holds. The domain provides the kinds of place. The application provides the layout.
2. **Shape of the records** - the columns of each table, their names, and their kinds. The domain provides the kinds of column. The application provides the columns.
3. **Lens of reading** - everything, a range of records, the records that meet a condition, or a steady stream of either, with or without an index behind the condition.
4. **Economy of storage** - whether data is compressed, whether indexes are kept, and when the archive is compacted.

Everything else, such as addressing, writing records, recording facts, honoring absence, checking shapes, and reporting failures, is the same job whatever the layout, shape, lens, or economy.

## 3. Ubiquitous language

**Archive** - this domain's unit of storage: one hierarchical file that holds a tree of places, with everything that describes and organizes them. An archive is created, opened, read, written, and closed as a whole.

**Open mode** - how an archive is opened: for reading only, for reading and changing an existing archive, for writing a fresh archive that discards what was there, for writing a fresh archive only if none exists, or for adding to an archive and creating it if it is absent. Adding is the careful default, because it never discards anything.

**Place** - anything addressable in the tree: a group, a table, or an array. Every place has a path. A place may have a title.

**Path** - the address of a place, written as names joined by slashes from the root, such as /features/calc/steps.

**Group** - a place that holds other places. A group is the only kind of place that can have places beneath it.

**Table** - a place that holds an ordered run of records, each with the same columns.

**Column** - a named, typed slot in every record of a table. A column has a name and a kind, may have a default, and may have an explicit position.

**Column kind** - the kind of value a column holds: text of a fixed width, a whole number, a decimal number, or a yes or no.

**Record** - one row of a table: one value for each column. Records keep the order in which they were added.

**Array** - a place that holds a block of numbers laid out in one or more dimensions, written whole when it is created.

**Attribute** - a small named fact attached to any place, such as a version label or a name. An attribute has one value, which is text, a number, or a yes or no.

**Place facts** - all the attributes of one place, read or written together as a single description of that place.

**Record collection** - the records of one table, read or written together as a single description of a set of things.

**Declared shape** - the columns and kinds an application says a table should have. It is written once and is the standard against which a stored table is judged.

**Stored name** - the short name a column or an attribute has inside the archive. The application may work with a longer, friendlier name for the same fact. Either name can be used to read the fact back.

**Shape drift** - any disagreement between a declared shape and a stored table: a declared column that is missing, a stored column that is not declared, a column of a different kind, or a text column of a different width.

**Shape check** - the comparison that finds shape drift. It reports every disagreement and changes nothing. **Enforcing** a shape check means turning a reported disagreement into a failure.

**Shape stamp** - a short, derived fingerprint of a declared shape, kept as an attribute on the table's own place. Two identical declared shapes always give the same stamp. Any change to a column's name, kind, or text width changes it.

**Condition** - a statement about the values in a column, such as a price above ten, used to choose which records are read or removed.

**Range** - a stretch of a table's records by position, from a start to a stop.

**Stream** - reading records one at a time, in order, without holding the whole result at once.

**Index** - a fully sorted lookup kept for one column so that conditions on that column are answered without scanning the whole table.

**Compression** - an optional reduction of stored size, chosen when a table or an array is created. It trades processing time for space.

**Compaction** - rewriting the archive with only live data, so that space left by removed records is returned.

**Absence stand-in** - the value stored in place of a left-out value. For an optional text it is the empty text. For a number it is zero. For a yes or no it is no.

**Single writer** - the rule that at any moment at most one writer may change an archive, and that no reader may overlap with that writer.

**Archive failure** - any failure of the archive as storage, always reported as such with the original cause kept beside it.

## 4. What the domain reads and operates on

**The data.** Records, facts, and blocks of numbers that an application wants to keep: items in a catalog, steps in a feature, readings from an instrument. The domain reads them as typed values at addresses and never needs to know what they mean.

**The layout.** The application's own choice of groups and paths is read as the vocabulary against which everything is placed and found. Whatever a path names must exist before it is asked for, or be created along with the thing placed there.

**The declared shapes.** Each table's columns and kinds are stated once by the application and are read as the standard for that table.

**The questions.** A read is a path, and optionally a range or a condition. A removal is a path and a condition. A shape check is a path and a declared shape.

**The conventions that give the domain its leverage.** A concept that needs both facts about itself and a collection of child records keeps its facts on a group and its records in a table beneath that group. Paths run from the root and nest in a way that reads like an outline of the application's concepts. A shape stamp sits on the table it describes, never on the group that holds it, because one group can hold several tables, each with its own shape. Short stored names stand in for longer working names. An application states each shape once and reuses it.

## 5. The behaviors

### 5.1 Archives: opening, closing, and existing

*Making an archive available and releasing it safely.*

An archive is opened in one of five modes. Reading only and reading with changes both require the archive to exist and to carry a recognized archive name ending. Writing fresh discards whatever was there. Writing fresh only if none exists refuses to proceed when the archive is already there. Adding creates the archive if it is absent and never discards anything. For every mode that writes, the folder that will hold the archive must already exist. An unrecognized mode is refused. Opening an archive that is already open is refused, and any operation attempted before an archive is open is refused.

Closing an archive saves anything still waiting to be written and then releases it, whether or not something went wrong in between. An application may also ask to save pending writes without closing, which is the way to be sure of durability after a large batch.

Whether an archive exists can be asked without opening it, and asking never creates it.

**Agnostic or variable:** agnostic. The same for every layout, shape, lens, and economy.

### 5.2 Places: groups, paths, and titles

*Giving data an address and a home.*

A group is created at a path, with an optional title. By default, any enclosing groups that do not yet exist are created along with it. A group can be asked for by path, and asking for one that does not exist is a failure. Whether a place exists at a path can be asked at any time. Creating a table or an array at a path likewise creates any enclosing groups that are missing, so placing data never needs a separate step to build its surroundings.

**Agnostic or variable:** variable along the layout axis. The behaviors are the same for every application. The groups and paths differ for each archive.

### 5.3 Tables: declaring and creating

*Giving typed records a home.*

A table is created at a path from a declared shape, with an optional title and an optional choice of compression. The columns, their names, their kinds, and the widths of text columns are fixed when the table is created and cannot be changed in place afterward. Asking for a table that does not exist is a failure. Asking for a table "or creating it" returns the stored table unchanged when it exists, and creates it from the declared shape when it does not. The compression choice applies only when a table is created. A stored table keeps whatever compression it was created with.

**Agnostic or variable:** variable along the shape axis. The kinds of column are fixed by the domain. The columns are the application's.

### 5.4 Records: adding, reading, and removing

*Writing records and getting them back in the form people expect.*

Records are added to the end of a table, one or many at a time, and are saved when the batch is complete. A text value is stored in the table's own form and is handed back as ordinary text. A column named in a record that the table does not have is a failure.

Records are read in four ways: all of them, a range by position, only those that meet a condition, or as a stream in order. A read by range and a read by condition are alternatives. When a condition is given it decides which records are returned. Reading returns ordinary values, never storage artifacts, so text comes back as text and numbers as numbers. A stream resolves its path and condition when it is asked for, so a missing place or a malformed condition is a failure at that moment, and only the handing back of the records themselves is spread out over time.

Records are removed by condition, and the count removed is reported. Removal does not make the archive smaller. Records have no individual identity in the domain: the way to change a record is to remove it and add its replacement, which puts the replacement at the end.

**Agnostic or variable:** variable along the lens axis. A read by range, by condition, and as a stream differ. The typing of values and the order of records are the same.

### 5.5 Arrays: blocks of numbers

*Keeping bulk numeric data beside the records that describe it.*

An array is created at a path from a block of numbers, with an optional title. Without compression it is stored plain. When compression is asked for, it is stored in a chunked form that can be compressed, so the choice to compress changes how the block is stored, not what it holds. An array can be asked for by path, and asking for one that does not exist is a failure. The domain creates and fetches arrays and does not define changing one after it has been created.

**Agnostic or variable:** agnostic. Only the economy axis varies, through the compression choice.

### 5.6 Facts: attributes on places

*Describing a place with small named facts.*

An attribute is set on a place by name. One attribute can be read by name, or all of a place's own facts can be read together as place facts. The facts the archive keeps for itself, such as storage details and the place's title, are not part of a place's own facts and are never returned with them. Setting or reading a fact on a place that does not exist is a failure. Text comes back as text and numbers as ordinary numbers.

**Agnostic or variable:** agnostic. What the facts say is the application's. How they are kept and read is the same everywhere.

### 5.7 Shapes: declaring, checking, stamping, and changing

*Keeping a stored table honest about the shape it was meant to have.*

A table's declared shape is the standard. The shape check compares it with the stored table in both directions and reports every disagreement: a declared column that is missing, a stored column that is not declared, a column of a different kind, and a text column of a different width, whether narrower or wider. The check never fails by itself. It only reports.

Enforcement is separate and is something the application asks for. When it is asked for, any reported disagreement becomes a failure, and the full list of disagreements is attached to it. When the table carries a shape stamp, enforcement also compares that stamp with the stamp of the declared shape, unless the application says to look at columns only. Opening or creating a table never runs the check on its own, because it would add cost and surprise to every access, so a table behind its declared shape is handed back as it is until someone asks.

A shape stamp is written on the table's own place at the time the table is first created through the collection path. Tables created some other way may carry no stamp, and nothing demands that they do.

A stored table cannot change shape in place. When its shape must change, the way to do it today is to read every record under the old shape, create a new table under the new shape beside it, write each record into the new one, remove the old table, put the new one in its place, and stamp it. No helper carries this out.

**Agnostic or variable:** agnostic. The disagreements the check can find, and the rule that enforcing is opt-in, are the same for every table. The shapes themselves are the application's.

### 5.8 Absence: stand-ins and stored names

*Letting a left-out value come back the way it went in, where the archive allows.*

An archive cannot store "no value" in a text column or in an attribute. For an optional text, the domain agrees on one stand-in: the empty text. A field that is declared as optional is stored as the empty text when it has no value, and a stored empty text is read back as no value. A field that is not declared as optional is stored the same way but comes back as an empty text, not as no value. When a record collection or place facts are described in the application's own terms, the no-value is preserved right up to the moment of storage and restored right after reading.

Numbers and yes or no values have no such rule. A left-out number is stored as zero and a left-out yes or no is stored as no, and they are read back as those values.

A fact or a column can be known to the archive by a short stored name and to the application by a longer working name. Either name is accepted when reading it back. Declarations of optional fields always use the working name.

When a stored record or a set of place facts lacks a field entirely, the field is not invented. The field's own default stands.

**Agnostic or variable:** agnostic. The stand-ins are fixed by the domain. Which fields are optional is the application's choice.

### 5.9 Indexes: speeding up conditions

*Making large tables answerable by condition.*

An index can be created on one column of a table, fully sorted. Once an index exists, no other step is needed to make use of it: every condition on that column, whether in a read, a stream, or a removal, uses it automatically. Whether a column has an index can be asked. Creating an index on a column that does not exist, or one that is already indexed, is a failure.

An index goes stale as records are added. Bringing it up to date is always something the application does explicitly, for one column or for every indexed column of the table. Asking to refresh a column that was never indexed is a failure, not a quiet no-op, because a quiet no-op would hide a mistaken assumption. An index is not refreshed by adding records or by saving, because that would add cost to every write whether or not the table has an index.

**Agnostic or variable:** variable along the economy axis. Whether to index, and which columns, is the application's choice. How an index behaves is the same for every table.

### 5.10 Economy: compression and compaction

*Trading processing time for space, deliberately.*

Nothing is compressed unless asked. Compression is a choice made when a table or an array is created. It pays for itself on large, long-lived, rarely rewritten data and does not on small or short-lived data.

Removing records never returns space. Compaction rewrites the whole archive with only what is alive, and its cost grows with the size of the archive, not with the amount removed. It keeps every index, and it keeps each place's existing compression unless a new compression choice is given, in which case that choice is applied during the same pass. After compaction the archive is open again in the same mode, so an application can carry on at once. A failure of the copy or of the replacement is reported as a failure of compaction.

**Agnostic or variable:** variable along the economy axis. What to compress and when to compact is the application's choice. The mechanics are the same.

### 5.11 Safety: one writer, honest failures

*Making sure the archive never fails quietly.*

At most one writer may change an archive at a time, and no reader may overlap that writer. Any number of readers may read together when nobody is writing. The domain provides no locking of its own, and the surrounding platform's locking is unreliable on some systems, notably network file systems, so an application that needs several writers must make one writer the owner of the archive and have the others go through it. The domain has no concurrent form of its own: access is one operation after another, and an application that wants concurrency must keep every operation short and self-contained, and never hold one open archive across several tasks at once.

Every failure of the archive is reported as a failure of the archive, not as a failure of the application's own rules, with the original cause kept beside it. Failures are specific: the archive is absent, has the wrong name ending, is opened in an unknown mode, is already open, is not yet open, a place is missing, a group or table could not be created, a read or a condition could not be carried out, a write or a removal or the creation of an array failed, a shape disagrees, an index could not be made or refreshed, or compaction failed. A failure that has nothing to do with the archive is never relabeled as one.

**Agnostic or variable:** agnostic.

### 5.12 Missing archives: the empty read and the strict read

*Giving "nothing here yet" one meaning where it is expected, and a loud meaning where it is not.*

When an application reads a collection of records from an archive that does not exist yet, the answer is empty: nothing for a single record, an empty list for many, no records for a stream, and no for an existence question. The same holds for place facts: nothing found, and no. None of these reads create the archive. Where the archive exists but the table or place within it does not, the answer is the same empty one.

Opening an archive directly for reading or for reading with changes, when it does not exist, is a failure. A missing archive is a normal empty read for something that was never written, and it is an error for a caller that expected the archive to be there. An application that wants to survive a missing archive asks whether it exists first, and never opens in the adding mode just to read, because that mode would create it.

Writing, removing records, and checking a shape all open the archive and may create it. Removing from a missing archive is not an empty read.

**Agnostic or variable:** agnostic. The two stances are fixed by the domain.

## 6. How the behaviors compose

The behaviors form one path from placing to keeping, with checking and safety alongside:

```mermaid
flowchart LR
    P[Open the archive] --> G[Place data at an address]
    G --> S[Declare its shape]
    S --> R[Record facts and records]
    R --> F[Read by address, range, or condition]
    S --> C[Check the shape]
    F --> I[Index the busy columns]
    R --> K[Compress and compact]
```

- **Place and declare.** The archive is opened, groups are created, and each table is created from a declared shape.
- **Record.** Facts are set on places and records are added to tables. Absent values are given their stand-ins.
- **Read.** Records and facts are read whole, by range, by condition, or as a stream. A missing archive reads as empty.
- **Keep.** Indexes are created and refreshed, compression is chosen at creation, and the archive is compacted when removal has left space unused.
- **Alongside.** Shape checks can be run at any time, and every failure is reported as one of the archive.

Two compositions matter most. A place with its own facts and its child records composes place facts on a group with a record collection in a table beneath it, so one concept is stored across both and found through one path. A shape check composes the declared shape with the stored table and, when present, the shape stamp, and returns either nothing to report or a list of disagreements.

## 7. Relationships and cross-boundary rules

### 7.1 Containment

An archive holds a tree of places. A group holds places. A table holds records, and a record holds one value for each of the table's columns. An array holds one block of numbers. Any place may carry any number of attributes. A table carries its shape stamp as one of its own attributes. A concept that needs both its own facts and a collection of child records keeps the facts on a group and the records in a table beneath it. The two are separate pieces of storage, found by the same path and by a path beneath it.

### 7.2 What attaches to a place

Title, attributes, shape stamp, indexes, compression, and the records or numbers it holds all attach to the place itself. A shape stamp attaches to the table, not to its parent group. This is deliberate: a group may hold several tables, each with its own shape, and a stamp on the group would mix their versions together and collide with the group's own unrelated facts. Whatever is true for a place at one depth is true at any depth.

### 7.3 Rules that keep references honest

- A place named by a path must exist before it is read, or be created together with the thing placed there. Enclosing groups are created along with a new place.
- A fact may be set or read only on a place that exists.
- A record may be written only with the columns its table has.
- An index may be created only on a column the table has, and only once.
- An index may be refreshed only if it was created.
- A shape check compares a declared shape with a stored table that exists.
- An archive opened directly for reading must exist. An archive opened for writing must have an existing folder to live in.

### 7.4 What does not cross a boundary

Where the archive file physically sits and which software reads it is not this domain's concern. The meaning of the values in a table is not this domain's concern. Which application may open the archive, and in which mode, is decided outside. The shapes the application declares belong to the application and are only checked here. The single-writer rule is stated here and has to be kept by the application.

## 8. The agnostic core and the variable edge

### 8.1 Built once

- Addressing: the path, the creation of enclosing groups, and the existence question.
- Typing: the column kinds, and the return of ordinary values from stored ones.
- Absence: the stand-ins and the restoration of no value for declared optional text.
- Checking: what counts as shape drift, the shape stamp, and the rule that enforcing is opt-in.
- The empty read and the strict read for missing archives.
- Indexing rules, compression choice at creation, and compaction.
- The single-writer rule and the honest reporting of failure.

### 8.2 Varies per application

- The layout of groups and paths.
- The columns, kinds, and text widths of each table, and the stored and working names of each fact.
- Which fields are optional.
- Which columns are indexed, which data is compressed, and when the archive is compacted.
- How an application arranges to have a single writer.

### 8.3 Entanglements, honestly stated

- **No way to change a record in place.** A record can be added or removed, and nothing else. A change is a removal and an addition, which moves the record to the end. Where order matters, this matters.
- **No way to remove a place.** Records can be removed from a table, but a group, a table, an array, or an attribute cannot be removed. The only ways to drop a whole table are the manual shape change in 5.7 and a rewrite of the archive.
- **Absence means different things by kind.** An optional text can come back as no value. A left-out number comes back as zero and a left-out yes or no comes back as no, and these cannot be told apart from real values. An application that needs to know whether a number was recorded has to keep that fact itself.
- **A shape cannot move.** A table is fixed at creation. Changing its shape today is a manual, many-step rewrite that every application writes for itself, and one version of it, removing the old table before the new one is safely in place, can lose the table if it fails halfway. A careful, optional, crash-safe way of rewriting a table onto its current declared shape has been proposed, with changes that lose information refused unless an application explicitly allows them, but it is not agreed and is not described here as part of the domain. Whether the domain should offer such a rewrite, and on which kinds of drift, is open.
- **The shape check is optional, so drift can sit unseen.** A table behind its declared shape is returned as it is. The stamp is written only when a table is created through the collection path, and a stale stamp with matching columns is a different matter from a column that has drifted.
- **Two ways to describe a shape.** An application can describe a table's columns as a plain description, or declare them in the form that actually creates the table. Only the second one is acted on. The first is informational, and nothing keeps the two in step.
- **Text widths are part of the shape.** Widening a text column is a shape change like any other, and a stored width that is wider than declared is drift too, not a harmless surplus.
- **Space is not returned by removal.** Only compaction returns it, and compaction costs in proportion to the whole archive.
- **Indexes go stale quietly.** Adding records does not refresh an index. The application must do it, and nothing reminds it to.
- **Compression is fixed at creation.** A stored table keeps its compression until a compaction is asked to change it. Plain arrays cannot be compressed at all, so asking for compression changes the kind of storage that is used.
- **No concurrent writing.** One writer at a time is a rule of the platform and not something this domain can enforce. No locking is offered, and the evidence for how the rule behaves comes from one family of operating systems.
- **No concurrent form.** The domain offers only one-operation-after-another access. Offering a concurrent form would invite the very overlap that corrupts an archive.
- **Collections and facts do not combine.** One concept that needs both a record collection and place facts keeps them as two separate pieces over the same archive. They cannot be one thing.
- **The archive name ending matters only for reading.** Reading requires a recognized ending. Writing does not check it.

## 9. Boundaries

### 9.1 Inside the domain

- Archives, their opening modes, and their closing.
- Places: groups, tables, and arrays, with paths and titles.
- Columns, column kinds, and declared shapes.
- Records: adding, reading by all, range, condition, and stream, and removing by condition.
- Attributes and place facts.
- Shape checks, shape drift, enforcement, and shape stamps.
- Absence stand-ins and stored names.
- Indexes, compression, and compaction.
- The empty read and the strict read for missing archives.
- Honest failure reporting.

### 9.2 Outside the domain

- **What the data means** - owned by the application that uses the archive.
- **Rules between records, such as uniqueness or relations** - owned by the application that uses the archive.
- **Several writers at once** - owned by the application, which must arrange a single owner for the archive.
- **A general engine for moving data from one shape to another** - not part of the domain today.
- **Showing, publishing, or transmitting data** - owned by the application that uses the archive.
- **Where the archive physically lives and how it is made available to readers** - owned by the platform it runs on.

## 10. Where this leads

Each item is a direction the analysis implies and is a candidate for its own proposal. None is agreed.

1. **A careful, optional shape rewrite** - an opt-in way to move a stored table onto its current declared shape without ever losing the table if something fails, with the classes of drift that may be rewritten, the ones that need explicit permission, and the ones that are always refused (5.7 and 8.3).
2. **Removing places** - a way to remove a group, a table, an array, or an attribute without rewriting the archive (8.3).
3. **Changing a record in place** - a way to replace a record without moving it to the end, if order matters to applications (5.4 and 8.3).
4. **One meaning for absence across kinds** - whether numbers and yes or no values should be able to come back as no value, as optional text can (5.8 and 8.3).
5. **One way to describe a shape** - reconciling the plain description and the declared form so that only one has to be stated (8.3).
6. **A guard for the single writer** - a way for the archive to refuse an overlapping writer instead of leaving it to the application (5.11 and 8.3).
7. **Rewriting very large tables** - changing a shape or compression for tables too large to hold at once (5.7 and 5.10).
