# Tools Plugins

Reusable Unreal Engine 5.8 plugins maintained by HexForgeDeveloper. The `main`
branch tracks UE 5.8; use the `5.5` branch for UE 5.5 compatibility. Extracted from
[Tools Project](https://github.com/HexForgeDeveloper/Tools-Project), including the
current UNotepad Verse editing support. This repository contains source code;
Unreal builds the modules for the consuming project.

## Included plugins

| Plugin | Purpose |
| --- | --- |
| ContentBrowserToolkit | Asset filters and dependency audits in Content Browser |
| CppTemplateGenerator | Configurable C++ class creation templates |
| DataAssetManager | Browse, edit, compare and validate Data Assets |
| OutlinerToolkit | Actor columns, batch actions and level audits |
| PerformanceInspector | Runtime performance captures and editor reports |
| TextureChannelPacker | Pack, repack and unpack texture channels |
| UNotepad | In-editor text, C++, Verse, JSON and CSV editing |
| ValidatorX | Blueprint and material validation rules |
| WireBundle | Bundle, align and reshape native reroutes in Blueprint and Material graphs |

See [PLUGIN_GUIDE.md](PLUGIN_GUIDE.md) for entry points, settings and workflows.
Most modules are editor-only. PerformanceInspector also has a runtime module.
Verse support is text editing and lexical highlighting, without a Verse compiler
or language server integration.

## Add to an Unreal project

From the root of a Git-tracked Unreal project:

```sh
git submodule add -b 5.8 https://github.com/HexForgeDeveloper/Tools-Plugins.git Plugins/ToolsPlugins
git add .gitmodules Plugins/ToolsPlugins
git commit -m "Add Tools Plugins submodule"
```

Unreal discovers the individual `.uplugin` files below `Plugins/ToolsPlugins`.
Enable the desired plugins in Edit > Plugins, regenerate project files where
needed, and build the project's Editor target. Requires Unreal Engine 5.8 and a
compatible C++ toolchain. For UE 5.5, use the separate `5.5` branch.

Do not keep another copy of the same plugin installed in the project or engine:
duplicate plugin/module names can prevent discovery or compilation.

## Clone a consuming project

```sh
git clone --recurse-submodules <project-url>
```

For an existing checkout:

```sh
git submodule update --init --recursive
```

## Update plugins deliberately

The parent project pins a specific commit, so other developers get the same
plugin version. From the parent project root:

```sh
git -C Plugins/ToolsPlugins fetch origin
git -C Plugins/ToolsPlugins checkout origin/5.8
git add Plugins/ToolsPlugins
git commit -m "Update Tools Plugins"
```

Build and test the consuming project before committing an updated pointer.

## Contribute changes from a submodule

Submodules commonly start with a detached HEAD. Create a branch inside the
submodule before editing, commit and push there first, then commit the updated
submodule pointer in the parent repository:

```sh
git -C Plugins/ToolsPlugins switch -c my-plugin-change
# Edit, build and test.
git -C Plugins/ToolsPlugins add <changed-files>
git -C Plugins/ToolsPlugins commit -m "Describe the plugin change"
git -C Plugins/ToolsPlugins push -u origin my-plugin-change
git add Plugins/ToolsPlugins
git commit -m "Update plugin revision"
```

The submodule downloads this entire collection. Enable only the plugins needed
in each project. Git cannot use a subdirectory as an independent submodule; for
independent downloads/versioning, each plugin would need its own repository.

Tools Project's existing plugin copies, a standalone Tools-Plugins clone, and
a game's Tools-Plugins submodule are separate working trees. Editing one does
not update the others.

WireBundle is currently developed in `ToolsProject/Plugins/WireBundle`. Verify
changes there, export the plugin sources and tests to this collection, then
build and test the collection in a disposable host. Preserve the collection's
DataAssetManager test fixtures, which do not require host-project assets.
Publish the reviewed collection commit before updating a game's submodule
pointer. Regenerate and build each consuming project's Editor target.
Replacing Tools Project's plugin copies with a submodule is a separate migration.

## Tests

In the Unreal Editor Session Frontend automation window, use these test filters:
`CppTemplateGenerator`, `DataAssetManager`, `OutlinerToolkit`,
`PerformanceInspector`, `UNotepad`, `ValidatorX`, `WireBundle`.

ContentBrowserToolkit and TextureChannelPacker currently have no dedicated
automation test modules. Tests should run in a disposable test project because
some create temporary assets.

## License

[MIT](LICENSE). Existing copyright notices are preserved.

## Standalone plugin synchronization

Pushes to `5.5` and `5.8` export changed CppTemplateGenerator, TextureChannelPacker
and DataAssetManager payloads to the **same version branch** of each standalone
repository. Destination version branches must already exist. `main` and unrelated
branches do not publish. Manual dispatch uses the selected release branch and can
select one plugin or all three. No-op exports create no commits.
The initial branch-creation push does not export the bootstrap payload. Wait for the
first validated Tools-Project synchronization before manually exporting a new branch.

The upstream Tools-Project publication must validate the exact source revision before
pushing to this collection. It uses a deploy key, allowing the downstream workflow to
trigger. GitHub's default GITHUB_TOKEN push behavior must not be used for that chain.

The export manages tracked `Source`, `Config`, `Content`, `Resources` and `Shaders`,
the plugin descriptor and `LICENSE`. Standalone README files, workflows and Git settings
are preserved. Generated/local files are excluded; stale payload files are removed only
inside managed directories. DataAssetManager's standalone release excludes its test
module and removes the development-only registration from the exported descriptor.

Required collection secrets (dedicated write-enabled deploy keys):

- `CPP_TEMPLATE_GENERATOR_DEPLOY_KEY`
- `TEXTURE_CHANNEL_PACKER_DEPLOY_KEY`
- `DATA_ASSET_MANAGER_DEPLOY_KEY`

Run payload and branch-routing regression tests with:

```sh
python -m unittest discover -s DevOps/Tests -p 'test_*.py' -v
```
