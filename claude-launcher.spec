Name:           claude-launcher
Version:        0.5.2
Release:        1%{?dist}
Summary:        Menu front-end that becomes the primary `claude`, wrapping Claude Code

License:        MIT
URL:            https://github.com/DigitalCyberSoft/claude-launcher
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildArch:      noarch

# Runtime tools the launcher itself uses. Claude Code is intentionally NOT
# a dependency: the launcher discovers an existing native/npm install and,
# via `claude install`, can install or switch builds on demand.
Requires:       bash
Requires:       coreutils
Requires:       /usr/bin/curl
Requires:       jq

# Owns the `claude` command name. There is no distribution `claude`
# package to conflict with. A user-level native install under
# ~/.local/bin precedes /usr/bin in a typical user PATH, so
# /etc/profile.d/claude-launcher.sh defines a `claude` shell function
# that resolves to the launcher ahead of PATH; the launcher discovers
# and wraps the native build either way.
Provides:       claude = %{version}-%{release}

%description
claude-launcher is a single Bash front-end for Claude Code. Installed as
/usr/bin/claude, it becomes the primary `claude` on the system: with no
arguments it shows an arrow-key menu (fresh / continue / resume sessions,
provider, model, effort, per-run toggles), and it execs the real Claude
Code binary underneath with the chosen environment and flags applied.

It never runs itself: it discovers the real Claude Code build (a native
install under ~/.local/share/claude/versions, or an npm install) and, when
none is present or when you run `claude install`, offers to install or
switch between the native and npm builds, including pinning older
versions. Switching a build only repoints the launcher's config; it never
touches ~/.claude (settings, sessions, credentials) or the launcher's own
configuration under ~/.config/claude-launcher.

Providers beyond Anthropic (Moonshot/Kimi, DeepSeek, Qwen, OpenAI, Grok,
OpenRouter, Amazon Bedrock) are supported by routing the same binary
through the appropriate endpoint, Claude Code's own Bedrock mode, or a
per-session LiteLLM proxy. A global bash
completion for `claude` is installed as well, plus a profile.d shell
function so `claude` reaches the launcher even when a user-level native
install precedes /usr/bin in PATH.

%prep
%autosetup -n %{name}-%{version}

%install
install -D -m 0755 claude-launcher %{buildroot}%{_bindir}/claude
# Global bash completion for `claude`; loads automatically for interactive
# shells (no ~/.bashrc sourcing needed).
install -D -m 0644 completions/claude.bash \
    %{buildroot}%{_datadir}/bash-completion/completions/claude
# Shell function so `claude` reaches the launcher even when a native
# ~/.local/bin/claude precedes /usr/bin in PATH.
install -D -m 0644 profile.d/claude-launcher.sh \
    %{buildroot}%{_sysconfdir}/profile.d/claude-launcher.sh
install -D -m 0644 README.md %{buildroot}%{_datadir}/doc/%{name}/README.md
install -D -m 0644 LICENSE %{buildroot}%{_datadir}/licenses/%{name}/LICENSE

%files
%{_bindir}/claude
%{_datadir}/bash-completion/completions/claude
%config(noreplace) %{_sysconfdir}/profile.d/claude-launcher.sh
%doc %{_datadir}/doc/%{name}/README.md
%license %{_datadir}/licenses/%{name}/LICENSE

%changelog
* Sat Dec 05 2026 DigitalCyberSoft <claude@dcs.io> - 0.5.2-1
- Add a Skip permissions menu toggle ([d]) that launches Claude Code with
  --dangerously-skip-permissions. It is remembered for the current
  directory only, with no global default, so a directory that never
  enabled it starts off. Hidden under uid 0 outside a sandbox, where
  Claude Code 2.1.337 refuses the flag

* Sat Dec 05 2026 DigitalCyberSoft <claude@dcs.io> - 0.5.1-1
- bedrock-claude: the account line read the Mantle endpoint's data
  retention setting, but bedrock-runtime, which Claude Code uses, has its
  own. With Mantle at aws_review and the runtime still at inherit, the menu
  showed aws_review while Fable was refused. It now reads the Bedrock
  control plane's GET /data-retention. The conf documents both settings
  and the IAM action the runtime one needs (bedrock:PutAccountDataRetention,
  which the default Bedrock API key policy lacks)

* Sat Dec 05 2026 DigitalCyberSoft <claude@dcs.io> - 0.5.0-1
- Add Amazon Bedrock as two providers. bedrock-claude runs Claude
  (Opus/Sonnet/Haiku 5.5, Fable 5.2/5.1) through Claude Code's own Bedrock
  mode, no proxy; Claude Code already knows the 1M window of its us.
  Bedrock ids. bedrock runs Amazon Ergo 1.0 through the per-session LiteLLM
  proxy over Bedrock's Converse API, since Claude Code's Bedrock mode only
  sends Claude-format requests. Both use a Bedrock API key
  (AWS_BEARER_TOKEN_BEDROCK)
- New conf fields: bedrock_region (Claude Code's Bedrock mode) and
  proxy_params (extra LiteLLM settings per model, e.g. aws_region_name)
- LiteLLM 1.112.1 refuses to start a proxy without a master key, which
  broke the openai and grok providers. The launcher now generates a random
  key per session, passes it to LiteLLM by environment, and gives Claude
  Code that key instead of the vendor key
- Ergo: input window 868928 (AWS's 1M includes the 131072 output), no
  --effort (LiteLLM sends it as Anthropic "thinking", and Ergo's own
  reasoning_effort made no measurable difference in testing)
- Fable on Bedrock needs the Region's data retention mode set to
  aws_review; the bedrock-claude account line shows the current mode

* Sat Nov 21 2026 DigitalCyberSoft <claude@dcs.io> - 0.4.2-1
- Find a per-user npm install under ~/.claude/local. Such an install is
  reached only through a ~/.bashrc alias, which also beats the profile.d
  function; once the alias was removed, the launcher reported "no Claude
  Code binary found" on a machine whose only build lived there
- README: an alias for `claude` in ~/.bashrc overrides the packaged shell
  function; delete it

* Tue Nov 10 2026 DigitalCyberSoft <claude@dcs.io> - 0.4.1-1
- Ship /etc/profile.d/claude-launcher.sh, a `claude` shell function that
  resolves to /usr/bin/claude ahead of PATH. A native install's
  ~/.local/bin/claude precedes /usr/bin and is rewritten by every native
  install or update, so the documented "rename it" workaround did not
  survive the next update

* Mon Nov 09 2026 DigitalCyberSoft <claude@dcs.io> - 0.4.0-1
- Drop the claude.ai-only Artifact tool family (--disallowedTools) on every
  third-party launch: it cannot work without the claude.ai connector, and
  DeepSeek 400s the whole request over its schema pattern. New per-conf
  disallowed_tools field for tools a specific endpoint rejects
- Models: claude-opus-5-5 (new default), claude-fable-5-1,
  claude-sonnet-5-5, claude-haiku-5-5; kimi-k3.1-pro(+highspeed);
  qwen3.8-flash; gpt-6-astra, gpt-6.1-sol/terra, gpt-6-sol/luna,
  gpt-5.6-terra/luna; grok-4.7, grok-4.6; OpenRouter stealth/crouton-alpha
  (ox-alpha retired), claude-opus-5.5, gpt-6-astra, gemini-4-argon
- OpenAI context pinned to the 922000-token input maximum, not the 1.05M
  window that includes output, so long sessions stay within limits
- Moonshot gains a context_map fallback so a model newer than the cached
  listing no longer falls back to Claude Code's 200K default

* Thu Sep 10 2026 DigitalCyberSoft <claude@dcs.io> - 0.3.0-1
- DeepSeek: follow the flash rename to `deepseek-flash` (DeepSeek-V4.1-
  Flash, which also carries vision); the retired `deepseek-v4-flash` alias
  is kept in context_map so state that still remembers it keeps working
- DeepSeek's K is 1024, not 1000: their API reference bounds max_tokens at
  "between 1 and 384K (393216)", so the output cap is 393216 (was 384000)
  and 1M context is 1048576 (was 1000000)
- Fix a model with no context_map entry getting NO context pin at all:
  selecting the newly-named deepseek-flash left Claude Code on its 200000
  fallback with no [1m] suffix. The picker discovers new model ids
  automatically, but their limits are declared per model
- Wire the xhigh effort level. `ultra` is accepted by DeepSeek's endpoint
  but rejected by Claude Code, which silently falls back to the default
  effort, so it is deliberately left out
- completions/README: track the renamed DeepSeek id

* Fri Aug 21 2026 DigitalCyberSoft <claude@dcs.io> - 0.2.0-1
- Add OpenRouter provider over its native Anthropic-compatible "skin"
  (direct endpoint, no proxy); pins ANTHROPIC_API_KEY empty so an
  Anthropic key cannot leak to a third-party host
- Seed stealth/ox-alpha and auto-surface cloaked "stealth/*" models as
  new models via the /api/v1/models catalog refresh
- write_efforts_map reads OpenRouter reasoning.supported_efforts, so
  per-model effort levels are honored (ox-alpha: low/high/max only)

* Wed Aug 05 2026 DigitalCyberSoft <claude@dcs.io> - 0.1.0-1
- Initial package: installs the launcher as /usr/bin/claude (primary
  `claude`), wrapping and discovering the real Claude Code build
- `claude install` opens the build chooser (native latest / specific
  version / npm user / npm system / switch active build)
- find_real_claude never resolves to a launcher (signature check), so the
  wrapper never execs itself
- Ships global bash completion for `claude`
  (/usr/share/bash-completion/completions/claude), refreshed to 2.1.222
  flags/subcommands and completing the launcher's provider model ids
