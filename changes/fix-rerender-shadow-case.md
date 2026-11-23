kind: fixed
reason: tests/test_package_install_rerender.py::test_a_copy_of_a_file_a_render_read_in_the_project_makes_it_stale[package] failed on Windows since #251 step 2

render_key.Resolver.build_manifest stored the TeX files a render read from outside the project and the framework
(installed theme and citation packages, the TeX distribution) under dep_hash.norm(path), which os.path.normcase
lower-cases on Windows. render_evidence.inventory_state looks such a file's stem up in the search inventory and
compares its place with the inventory's real-case paths, so on Windows the stem never matched, the stored
inventory left it out, and a file of the same name added to the project (which TeX finds first) left the render
fresh. tex_files now keeps the path as TeX read it; norm(path) still de-duplicates. Renders stored before this
keep their old lists and are checked as before until they are rendered again.

NEW: A project copy of a theme's file is noticed on Windows.
- On Windows, putting a file into the project with the same name as a file an installed theme or citation format provides (its template, say) now marks the previews that used the package's file as outdated, as it already did for the framework's files.
