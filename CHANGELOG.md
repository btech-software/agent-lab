# CHANGELOG

<!-- version list -->

## v1.19.0 (2026-12-20)

### Bug Fixes

- Harden OpenAI streaming cleanup and shared rate limiter
  ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Offload OpenAI rate limiter checks off the event loop
  ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Redact provider details from OpenAI 5xx responses
  ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Roll back all multi-choice messages and tolerate malformed usage
  ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Share OpenAI rate limiter via singleton provider
  ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

### Build System

- **deps**: Bump filelock from 3.32.7 to 4.3.0
  ([#449](https://github.com/btech-software/agent-lab/pull/449),
  [`836460a`](https://github.com/btech-software/agent-lab/commit/836460a518ae980f05bef92f4f812fe9d49307a1))

- **deps**: Bump langwatch from 1.4.0 to 2.2.0
  ([#452](https://github.com/btech-software/agent-lab/pull/452),
  [`ba6a9fc`](https://github.com/btech-software/agent-lab/commit/ba6a9fc71ad42111f309ceec8daad0d6144ebb18))

### Features

- Add per-tenant rate limits to the OpenAI adapter
  ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Add stream correlation and Redis pubsub delta updates
  ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Adjusts gitignore ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Bound OpenAI request inputs and return OpenAI 413 errors
  ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Completions api adapter ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Enforce active agent-name uniqueness at the database boundary
  ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Models api adapter ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Openai api adapter adjusts ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- OpenAI completions adapter ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Publish incremental agent deltas for streaming runs
  ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Serve OpenAI SSE from the pubsub streaming iterator
  ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Stream OpenAI chat completions from Redis pubsub updates
  ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Unique name enforcing ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

### Testing

- Add OpenAI endpoint integration coverage
  ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Consolidate OpenAI model coverage and clean notebook artifacts
  ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))

- Cover OpenAI tenant isolation and document streaming limits
  ([#457](https://github.com/btech-software/agent-lab/pull/457),
  [`97ae3ce`](https://github.com/btech-software/agent-lab/commit/97ae3ce608823de3337e1bc86b06ed112910be2d))


## v1.18.2 (2026-12-16)

### Bug Fixes

- Dec release 2 ([#456](https://github.com/btech-software/agent-lab/pull/456),
  [`1ac0f37`](https://github.com/btech-software/agent-lab/commit/1ac0f37585f026f5ea23ef4858b6dda4c8c34df7))

- Vulnerabilities adjusts pack 1 ([#456](https://github.com/btech-software/agent-lab/pull/456),
  [`1ac0f37`](https://github.com/btech-software/agent-lab/commit/1ac0f37585f026f5ea23ef4858b6dda4c8c34df7))

- Vulnerabilities adjusts pack 2 ([#456](https://github.com/btech-software/agent-lab/pull/456),
  [`1ac0f37`](https://github.com/btech-software/agent-lab/commit/1ac0f37585f026f5ea23ef4858b6dda4c8c34df7))

- Vulnerabilities adjusts pack 3 ([#456](https://github.com/btech-software/agent-lab/pull/456),
  [`1ac0f37`](https://github.com/btech-software/agent-lab/commit/1ac0f37585f026f5ea23ef4858b6dda4c8c34df7))


## v1.18.1 (2026-12-16)

### Bug Fixes

- Vulnerabilities adjusts pack 1 ([#455](https://github.com/btech-software/agent-lab/pull/455),
  [`409e730`](https://github.com/btech-software/agent-lab/commit/409e730549d89bb0ed812e63acf4ec306e144a16))

### Build System

- **deps**: Bump the uv-minor-patch group across 1 directory with 7 updates
  ([#446](https://github.com/btech-software/agent-lab/pull/446),
  [`88e8fa3`](https://github.com/btech-software/agent-lab/commit/88e8fa366f397f243b439525a8c55e6251049f9e))

- **deps**: Bump the uv-minor-patch group with 14 updates
  ([#451](https://github.com/btech-software/agent-lab/pull/451),
  [`f098644`](https://github.com/btech-software/agent-lab/commit/f09864480340c25e3b10a4dc1ec58687f70f8696))

- **deps**: Bump the uv-minor-patch group with 7 updates
  ([#450](https://github.com/btech-software/agent-lab/pull/450),
  [`62e6595`](https://github.com/btech-software/agent-lab/commit/62e6595d1f5608a7b8dffd86da744148b2e008bf))

- **deps**: Update fastapi[standard] requirement
  ([#453](https://github.com/btech-software/agent-lab/pull/453),
  [`c566037`](https://github.com/btech-software/agent-lab/commit/c5660370cd0bb2198814feb1cd8c1daac49c9ecc))

- **deps**: Update fastapi[standard] requirement
  ([#447](https://github.com/btech-software/agent-lab/pull/447),
  [`77fc99a`](https://github.com/btech-software/agent-lab/commit/77fc99a90e9c3863ee0f1f334a5c3af4012815e7))


## v1.18.0 (2026-11-28)

### Bug Fixes

- Adjusts for simulation ([#445](https://github.com/btech-software/agent-lab/pull/445),
  [`6cae637`](https://github.com/btech-software/agent-lab/commit/6cae6372b7cea98ebafc049b1fd96920b32ac518))

- Adjusts simulations 1 ([#445](https://github.com/btech-software/agent-lab/pull/445),
  [`6cae637`](https://github.com/btech-software/agent-lab/commit/6cae6372b7cea98ebafc049b1fd96920b32ac518))

- Removes gen plans ([#445](https://github.com/btech-software/agent-lab/pull/445),
  [`6cae637`](https://github.com/btech-software/agent-lab/commit/6cae6372b7cea98ebafc049b1fd96920b32ac518))

- Simulation environment fixed ([#445](https://github.com/btech-software/agent-lab/pull/445),
  [`6cae637`](https://github.com/btech-software/agent-lab/commit/6cae6372b7cea98ebafc049b1fd96920b32ac518))

- Sonar issues implemented ([#445](https://github.com/btech-software/agent-lab/pull/445),
  [`6cae637`](https://github.com/btech-software/agent-lab/commit/6cae6372b7cea98ebafc049b1fd96920b32ac518))

- Toggles env credential, safer env ([#445](https://github.com/btech-software/agent-lab/pull/445),
  [`6cae637`](https://github.com/btech-software/agent-lab/commit/6cae6372b7cea98ebafc049b1fd96920b32ac518))

### Features

- Fall back to function calling when response_format is unsupported
  ([#445](https://github.com/btech-software/agent-lab/pull/445),
  [`6cae637`](https://github.com/btech-software/agent-lab/commit/6cae6372b7cea98ebafc049b1fd96920b32ac518))

- Report browser tool failures to the calling agent
  ([#445](https://github.com/btech-software/agent-lab/pull/445),
  [`6cae637`](https://github.com/btech-software/agent-lab/commit/6cae6372b7cea98ebafc049b1fd96920b32ac518))

- Surface language model provider errors as 502/504
  ([#445](https://github.com/btech-software/agent-lab/pull/445),
  [`6cae637`](https://github.com/btech-software/agent-lab/commit/6cae6372b7cea98ebafc049b1fd96920b32ac518))


## v1.17.13 (2026-11-27)

### Bug Fixes

- Pin browser-use below 1.0 so template bakes stay importable
  ([#442](https://github.com/btech-software/agent-lab/pull/442),
  [`52537a3`](https://github.com/btech-software/agent-lab/commit/52537a30976a5a4b7ae372a1d9ce626bc2534b69))

- Streaming adjusts on litellm + cloudflare
  ([#444](https://github.com/btech-software/agent-lab/pull/444),
  [`3b57163`](https://github.com/btech-software/agent-lab/commit/3b571631d6403c2d2d7ab75d724d4e171c523ef3))

### Build System

- **deps**: Bump dnspython from 2.9.0 to 2.9.2
  ([#438](https://github.com/btech-software/agent-lab/pull/438),
  [`e1508f7`](https://github.com/btech-software/agent-lab/commit/e1508f7a06ff7c61ad4d9e459bad01732989f20e))

- **deps**: Bump oauthlib from 4.0.0 to 4.0.1
  ([#434](https://github.com/btech-software/agent-lab/pull/434),
  [`f18e60a`](https://github.com/btech-software/agent-lab/commit/f18e60af40d17f052b34b4da948ea60da346016c))

- **deps**: Bump soupsieve from 3.0.3 to 4.0
  ([#437](https://github.com/btech-software/agent-lab/pull/437),
  [`ffc0541`](https://github.com/btech-software/agent-lab/commit/ffc0541a01240de7c713a0d126428c86d3c0bc59))

- **deps**: Bump the uv-minor-patch group across 1 directory with 16 updates
  ([#435](https://github.com/btech-software/agent-lab/pull/435),
  [`275683c`](https://github.com/btech-software/agent-lab/commit/275683cedaad44da310d33c35180bf0707dcc003))

- **deps**: Bump the uv-minor-patch group across 1 directory with 22 updates
  ([#443](https://github.com/btech-software/agent-lab/pull/443),
  [`6cd5e8f`](https://github.com/btech-software/agent-lab/commit/6cd5e8fca674ffb80ad328535f64889a3dbb160b))

- **deps**: Bump tornado from 6.6 to 6.6.1
  ([#439](https://github.com/btech-software/agent-lab/pull/439),
  [`f148960`](https://github.com/btech-software/agent-lab/commit/f148960d8b2edde0f292acd109030608c07b6850))

- **deps**: Update fastapi[standard] requirement from ~=0.139.0 to >=0.139,<0.163
  ([#433](https://github.com/btech-software/agent-lab/pull/433),
  [`04b392b`](https://github.com/btech-software/agent-lab/commit/04b392b82cfa60189e5ab7999ee4418580d5435f))

- **deps-dev**: Bump langfuse from 4.14.1 to 5.1.0
  ([#432](https://github.com/btech-software/agent-lab/pull/432),
  [`24f058b`](https://github.com/btech-software/agent-lab/commit/24f058bf19c5772fd7619e6bee52f2461e692b17))


## v1.17.12 (2026-11-02)

### Bug Fixes

- Security audit findings ([#430](https://github.com/btech-software/agent-lab/pull/430),
  [`cc5d016`](https://github.com/btech-software/agent-lab/commit/cc5d016ff10490cbcaafb7d0e4ec31fffeaf2635))


## v1.17.11 (2026-11-02)

### Bug Fixes

- Adds input / output logging to litellm
  ([#429](https://github.com/btech-software/agent-lab/pull/429),
  [`aeb775f`](https://github.com/btech-software/agent-lab/commit/aeb775f2ba006efc8650136df4bb56b341b5f9af))

### Build System

- **deps**: Bump authlib from 1.7.2 to 1.9.1
  ([#423](https://github.com/btech-software/agent-lab/pull/423),
  [`720baf9`](https://github.com/btech-software/agent-lab/commit/720baf953cc6b195780fa9a08324a76315485c28))

- **deps**: Bump dnspython from 2.8.0 to 2.9.0
  ([#428](https://github.com/btech-software/agent-lab/pull/428),
  [`60f501d`](https://github.com/btech-software/agent-lab/commit/60f501d6dbfd23f8dd65d7a54233705fc811c8af))

- **deps**: Bump filelock from 3.32.7 to 4.2.1
  ([#427](https://github.com/btech-software/agent-lab/pull/427),
  [`9065725`](https://github.com/btech-software/agent-lab/commit/9065725f3aa26f1330b438503454ff363a482b9d))

- **deps**: Bump joserfc from 1.7.3 to 1.7.6
  ([#425](https://github.com/btech-software/agent-lab/pull/425),
  [`6fd70e9`](https://github.com/btech-software/agent-lab/commit/6fd70e91a48dd3c9cc80934e7e0eb51ee0f91596))

- **deps**: Bump pyasn1 from 0.6.4 to 0.6.5
  ([#422](https://github.com/btech-software/agent-lab/pull/422),
  [`5805ff6`](https://github.com/btech-software/agent-lab/commit/5805ff61a3df410ffe5175158a5b34cbd9eb20fd))

- **deps**: Bump pypdf from 6.21.2 to 6.21.4
  ([#424](https://github.com/btech-software/agent-lab/pull/424),
  [`6e0c272`](https://github.com/btech-software/agent-lab/commit/6e0c272059b986c43706f72479c59b61957d887c))

- **deps**: Bump tornado from 6.5.10 to 6.6
  ([#426](https://github.com/btech-software/agent-lab/pull/426),
  [`a09098a`](https://github.com/btech-software/agent-lab/commit/a09098a3fd73bb93e742af53635cdff84d637b87))


## v1.17.10 (2026-10-31)

### Bug Fixes

- Adjust agents parallel execution ([#421](https://github.com/btech-software/agent-lab/pull/421),
  [`bdb6f19`](https://github.com/btech-software/agent-lab/commit/bdb6f198bee67374538b5a1d8280da6a3eb09286))

- Cookiecutter adjusts, defaults to false
  ([#421](https://github.com/btech-software/agent-lab/pull/421),
  [`bdb6f19`](https://github.com/btech-software/agent-lab/commit/bdb6f198bee67374538b5a1d8280da6a3eb09286))

- Oct patch 3 ([#421](https://github.com/btech-software/agent-lab/pull/421),
  [`bdb6f19`](https://github.com/btech-software/agent-lab/commit/bdb6f198bee67374538b5a1d8280da6a3eb09286))

- Security audit findings 1 ([#421](https://github.com/btech-software/agent-lab/pull/421),
  [`bdb6f19`](https://github.com/btech-software/agent-lab/commit/bdb6f198bee67374538b5a1d8280da6a3eb09286))

- Security audit findings 2 ([#421](https://github.com/btech-software/agent-lab/pull/421),
  [`bdb6f19`](https://github.com/btech-software/agent-lab/commit/bdb6f198bee67374538b5a1d8280da6a3eb09286))

### Build System

- **deps**: Bump the uv-minor-patch group with 6 updates
  ([#420](https://github.com/btech-software/agent-lab/pull/420),
  [`c8918fe`](https://github.com/btech-software/agent-lab/commit/c8918fe44dcb70ec6b01f694e405a61928bdcf64))


## v1.17.9 (2026-10-25)

### Bug Fixes

- Mcp json adjusts ([#419](https://github.com/btech-software/agent-lab/pull/419),
  [`def701b`](https://github.com/btech-software/agent-lab/commit/def701b6112ec24870b745901ec42a70031dab3f))

- Update LiteLLM chart and image versions; enhance model configuration
  ([#419](https://github.com/btech-software/agent-lab/pull/419),
  [`def701b`](https://github.com/btech-software/agent-lab/commit/def701b6112ec24870b745901ec42a70031dab3f))

### Build System

- **deps**: Bump aiohttp from 3.14.3 to 3.14.4
  ([#419](https://github.com/btech-software/agent-lab/pull/419),
  [`def701b`](https://github.com/btech-software/agent-lab/commit/def701b6112ec24870b745901ec42a70031dab3f))

- **deps**: Bump fastapi-keycloak-middleware from 1.6.0 to 2.0.0
  ([#419](https://github.com/btech-software/agent-lab/pull/419),
  [`def701b`](https://github.com/btech-software/agent-lab/commit/def701b6112ec24870b745901ec42a70031dab3f))

- **deps**: Bump filelock from 3.29.7 to 4.2.1
  ([#419](https://github.com/btech-software/agent-lab/pull/419),
  [`def701b`](https://github.com/btech-software/agent-lab/commit/def701b6112ec24870b745901ec42a70031dab3f))

- **deps**: Bump filelock from 3.29.7 to 4.2.1
  ([#416](https://github.com/btech-software/agent-lab/pull/416),
  [`f8cf485`](https://github.com/btech-software/agent-lab/commit/f8cf4855b6c1152b09dcdf4a53bb0559a4b9e52d))

- **deps**: Bump langgraph-checkpoint-postgres from 3.1.2 to 3.1.3
  ([#419](https://github.com/btech-software/agent-lab/pull/419),
  [`def701b`](https://github.com/btech-software/agent-lab/commit/def701b6112ec24870b745901ec42a70031dab3f))

- **deps**: Bump pillow from 12.3.0 to 13.0.0
  ([#419](https://github.com/btech-software/agent-lab/pull/419),
  [`def701b`](https://github.com/btech-software/agent-lab/commit/def701b6112ec24870b745901ec42a70031dab3f))

- **deps**: Bump pypdf from 6.20.1 to 6.21.2
  ([#419](https://github.com/btech-software/agent-lab/pull/419),
  [`def701b`](https://github.com/btech-software/agent-lab/commit/def701b6112ec24870b745901ec42a70031dab3f))

- **deps**: Bump the uv-minor-patch group across 1 directory with 14 updates
  ([#418](https://github.com/btech-software/agent-lab/pull/418),
  [`74bfedc`](https://github.com/btech-software/agent-lab/commit/74bfedc6fb473caff23d3a0d49273c37a1043f67))

- **deps**: Bump virtualenv from 21.14.5 to 21.14.13
  ([#419](https://github.com/btech-software/agent-lab/pull/419),
  [`def701b`](https://github.com/btech-software/agent-lab/commit/def701b6112ec24870b745901ec42a70031dab3f))


## v1.17.8 (2026-10-17)

### Bug Fixes

- Doc adjusts 2 ([#408](https://github.com/btech-software/agent-lab/pull/408),
  [`eb1d838`](https://github.com/btech-software/agent-lab/commit/eb1d8381d4d29eb3cc991b1de5c6cf7b415471de))

- Documentation adjusts in tutorial ([#408](https://github.com/btech-software/agent-lab/pull/408),
  [`eb1d838`](https://github.com/btech-software/agent-lab/commit/eb1d8381d4d29eb3cc991b1de5c6cf7b415471de))

- Documentation updat 2e ([#408](https://github.com/btech-software/agent-lab/pull/408),
  [`eb1d838`](https://github.com/btech-software/agent-lab/commit/eb1d8381d4d29eb3cc991b1de5c6cf7b415471de))

- Documentation update 3 ([#408](https://github.com/btech-software/agent-lab/pull/408),
  [`eb1d838`](https://github.com/btech-software/agent-lab/commit/eb1d8381d4d29eb3cc991b1de5c6cf7b415471de))

- Documentation update 4 ([#408](https://github.com/btech-software/agent-lab/pull/408),
  [`eb1d838`](https://github.com/btech-software/agent-lab/commit/eb1d8381d4d29eb3cc991b1de5c6cf7b415471de))


## v1.17.7 (2026-10-16)

### Bug Fixes

- Documentation update ([#407](https://github.com/btech-software/agent-lab/pull/407),
  [`2b960a7`](https://github.com/btech-software/agent-lab/commit/2b960a7fe886310bcc593d4132613a3cb07ef63c))

- Langwatch and documentation update ([#407](https://github.com/btech-software/agent-lab/pull/407),
  [`2b960a7`](https://github.com/btech-software/agent-lab/commit/2b960a7fe886310bcc593d4132613a3cb07ef63c))

- Langwatch terraform refactoring, sso support pinned
  ([#407](https://github.com/btech-software/agent-lab/pull/407),
  [`2b960a7`](https://github.com/btech-software/agent-lab/commit/2b960a7fe886310bcc593d4132613a3cb07ef63c))


## v1.17.6 (2026-10-16)

### Bug Fixes

- Adjusts security policy doc ([#406](https://github.com/btech-software/agent-lab/pull/406),
  [`e1ca183`](https://github.com/btech-software/agent-lab/commit/e1ca18347c9c0754e2a4736f95a27bf8c3f1dae2))

- Provision elastic cluster for observability
  ([#406](https://github.com/btech-software/agent-lab/pull/406),
  [`e1ca183`](https://github.com/btech-software/agent-lab/commit/e1ca18347c9c0754e2a4736f95a27bf8c3f1dae2))


## v1.17.5 (2026-10-15)

### Bug Fixes

- Create SECURITY.md for security policy and reporting
  ([#405](https://github.com/btech-software/agent-lab/pull/405),
  [`618cff0`](https://github.com/btech-software/agent-lab/commit/618cff0bf8d4689902a93bd7c4ff9eef80c94bd6))

- Update dependencies and enhance logging configuration for OTel
  ([#405](https://github.com/btech-software/agent-lab/pull/405),
  [`618cff0`](https://github.com/btech-software/agent-lab/commit/618cff0bf8d4689902a93bd7c4ff9eef80c94bd6))

### Build System

- **deps**: Bump fastmcp from 3.4.5 to 4.1.0
  ([#402](https://github.com/btech-software/agent-lab/pull/402),
  [`3cb5195`](https://github.com/btech-software/agent-lab/commit/3cb51952a506a068d00806ab4fc78444f1850665))

- **deps**: Bump langwatch-scenario from 0.7.26 to 1.6.0
  ([#397](https://github.com/btech-software/agent-lab/pull/397),
  [`3a4a2a0`](https://github.com/btech-software/agent-lab/commit/3a4a2a0d142d3a66e43035a115e125d3b663c675))

- **deps**: Bump the uv-minor-patch group across 1 directory with 26 updates
  ([#401](https://github.com/btech-software/agent-lab/pull/401),
  [`7f1ab54`](https://github.com/btech-software/agent-lab/commit/7f1ab54c02d49e022fda81fa4721c4f45e25d251))


## v1.17.4 (2026-10-15)

### Bug Fixes

- Fixed versions for grafana stack and docker image
  ([#404](https://github.com/btech-software/agent-lab/pull/404),
  [`8d595fe`](https://github.com/btech-software/agent-lab/commit/8d595fe8aea2cd585e8f188957f4cd7f24a2d637))

- Local docker compose observability stack adjusts
  ([#404](https://github.com/btech-software/agent-lab/pull/404),
  [`8d595fe`](https://github.com/btech-software/agent-lab/commit/8d595fe8aea2cd585e8f188957f4cd7f24a2d637))

- Tempo metrics update ([#404](https://github.com/btech-software/agent-lab/pull/404),
  [`8d595fe`](https://github.com/btech-software/agent-lab/commit/8d595fe8aea2cd585e8f188957f4cd7f24a2d637))

- Update dependencies and enhance logging configuration for OTel
  ([#404](https://github.com/btech-software/agent-lab/pull/404),
  [`8d595fe`](https://github.com/btech-software/agent-lab/commit/8d595fe8aea2cd585e8f188957f4cd7f24a2d637))

### Code Style

- Apply ruff format to test_metrics ([#404](https://github.com/btech-software/agent-lab/pull/404),
  [`8d595fe`](https://github.com/btech-software/agent-lab/commit/8d595fe8aea2cd585e8f188957f4cd7f24a2d637))


## v1.17.3 (2026-10-15)

### Bug Fixes

- Issue 382 closing ([#403](https://github.com/btech-software/agent-lab/pull/403),
  [`fbdba88`](https://github.com/btech-software/agent-lab/commit/fbdba88856c0efe65141e4561c74ab484f3dc84d))


## v1.17.2 (2026-10-15)

### Bug Fixes

- Dependabot adjusts ([#395](https://github.com/btech-software/agent-lab/pull/395),
  [`ed28306`](https://github.com/btech-software/agent-lab/commit/ed2830605a72f7bf9bf10deb014b83566a2b2d90))


## v1.17.1 (2026-10-08)

### Bug Fixes

- Actions pypi relase ([#393](https://github.com/btech-software/agent-lab/pull/393),
  [`eaa2b10`](https://github.com/btech-software/agent-lab/commit/eaa2b10faf659f329d4c1c20bc921963de8a489f))


## v1.17.0 (2026-10-08)

### Features

- Adaptive rag notebook run, jev flow test
  ([#390](https://github.com/btech-software/agent-lab/pull/390),
  [`4684887`](https://github.com/btech-software/agent-lab/commit/4684887c06c0e9cd3ac8d01db510d7eb9bd647dc))

- Add LiteLLM setup instructions and Terraform configuration
  ([#390](https://github.com/btech-software/agent-lab/pull/390),
  [`4684887`](https://github.com/btech-software/agent-lab/commit/4684887c06c0e9cd3ac8d01db510d7eb9bd647dc))

- Add SMTP configuration variables and update litellm environment secrets
  ([#390](https://github.com/btech-software/agent-lab/pull/390),
  [`4684887`](https://github.com/btech-software/agent-lab/commit/4684887c06c0e9cd3ac8d01db510d7eb9bd647dc))

- Add supervisor completion prompt handling and update related system prompts in voice memos and
  coordinator planner agents ([#390](https://github.com/btech-software/agent-lab/pull/390),
  [`4684887`](https://github.com/btech-software/agent-lab/commit/4684887c06c0e9cd3ac8d01db510d7eb9bd647dc))

- Adjusts for embeddings service with ollama (tests and notebook)
  ([#390](https://github.com/btech-software/agent-lab/pull/390),
  [`4684887`](https://github.com/btech-software/agent-lab/commit/4684887c06c0e9cd3ac8d01db510d7eb9bd647dc))

- Adjusts for experiment_utils ([#390](https://github.com/btech-software/agent-lab/pull/390),
  [`4684887`](https://github.com/btech-software/agent-lab/commit/4684887c06c0e9cd3ac8d01db510d7eb9bd647dc))

- Embeddingsgemma-2 model for embeddings in notebooks
  ([#390](https://github.com/btech-software/agent-lab/pull/390),
  [`4684887`](https://github.com/btech-software/agent-lab/commit/4684887c06c0e9cd3ac8d01db510d7eb9bd647dc))

- Enhance structured output handling and worker prompt integration across agents
  ([#390](https://github.com/btech-software/agent-lab/pull/390),
  [`4684887`](https://github.com/btech-software/agent-lab/commit/4684887c06c0e9cd3ac8d01db510d7eb9bd647dc))

- Implements litellm terraform script ([#390](https://github.com/btech-software/agent-lab/pull/390),
  [`4684887`](https://github.com/btech-software/agent-lab/commit/4684887c06c0e9cd3ac8d01db510d7eb9bd647dc))

- Introduces jev as decision engine for adaptive rag
  ([#390](https://github.com/btech-software/agent-lab/pull/390),
  [`4684887`](https://github.com/btech-software/agent-lab/commit/4684887c06c0e9cd3ac8d01db510d7eb9bd647dc))

- Logging with langfuse ([#390](https://github.com/btech-software/agent-lab/pull/390),
  [`4684887`](https://github.com/btech-software/agent-lab/commit/4684887c06c0e9cd3ac8d01db510d7eb9bd647dc))

- Oct release plan ([#390](https://github.com/btech-software/agent-lab/pull/390),
  [`4684887`](https://github.com/btech-software/agent-lab/commit/4684887c06c0e9cd3ac8d01db510d7eb9bd647dc))

- Project dependencies updates ([#390](https://github.com/btech-software/agent-lab/pull/390),
  [`4684887`](https://github.com/btech-software/agent-lab/commit/4684887c06c0e9cd3ac8d01db510d7eb9bd647dc))


## v1.16.1 (2026-08-01)

### Bug Fixes

- Project dependencies update ([#367](https://github.com/btech-software/agent-lab/pull/367),
  [`3a64f60`](https://github.com/btech-software/agent-lab/commit/3a64f60af8556139644086e6becae4db9f669e8e))

- Static file server adjust ([#367](https://github.com/btech-software/agent-lab/pull/367),
  [`3a64f60`](https://github.com/btech-software/agent-lab/commit/3a64f60af8556139644086e6becae4db9f669e8e))

- Static web pages release (3) ([#367](https://github.com/btech-software/agent-lab/pull/367),
  [`3a64f60`](https://github.com/btech-software/agent-lab/commit/3a64f60af8556139644086e6becae4db9f669e8e))


## v1.16.0 (2026-07-24)

### Features

- Add SPA auth exclusion pattern and static serving configuration
  ([#362](https://github.com/btech-software/agent-lab/pull/362),
  [`c0999b7`](https://github.com/btech-software/agent-lab/commit/c0999b7adb241303ba8d882a9a0ecac6a922289c))

- Updates project dependencies ([#362](https://github.com/btech-software/agent-lab/pull/362),
  [`c0999b7`](https://github.com/btech-software/agent-lab/commit/c0999b7adb241303ba8d882a9a0ecac6a922289c))

- Updates project dependencies (2) ([#362](https://github.com/btech-software/agent-lab/pull/362),
  [`c0999b7`](https://github.com/btech-software/agent-lab/commit/c0999b7adb241303ba8d882a9a0ecac6a922289c))


## v1.15.0 (2026-07-20)

### Bug Fixes

- Adjusts in cookiecutter library release (1)
  ([#355](https://github.com/btech-software/agent-lab/pull/355),
  [`ac024bf`](https://github.com/btech-software/agent-lab/commit/ac024bf04528d8e9a24f6938c58a595cca78160f))

- Adjusts in cookiecutter library release (2)
  ([#355](https://github.com/btech-software/agent-lab/pull/355),
  [`ac024bf`](https://github.com/btech-software/agent-lab/commit/ac024bf04528d8e9a24f6938c58a595cca78160f))

### Features

- Terraform aks gitops setup in cookiecutter
  ([#355](https://github.com/btech-software/agent-lab/pull/355),
  [`ac024bf`](https://github.com/btech-software/agent-lab/commit/ac024bf04528d8e9a24f6938c58a595cca78160f))


## v1.14.0 (2026-07-20)

### Features

- Add AKS GitOps infrastructure and configurations
  ([#354](https://github.com/btech-software/agent-lab/pull/354),
  [`081afb8`](https://github.com/btech-software/agent-lab/commit/081afb87bd903384485b182f3228fed5229e459b))


## v1.13.0 (2026-07-18)

### Features

- Release and claude marketplace ([#353](https://github.com/btech-software/agent-lab/pull/353),
  [`fecda0f`](https://github.com/btech-software/agent-lab/commit/fecda0f896ecae9269d98c7b9ece99e911864c55))


## v1.12.0 (2026-07-17)

### Features

- Cookiecutter template engine (1) ([#352](https://github.com/btech-software/agent-lab/pull/352),
  [`3f98096`](https://github.com/btech-software/agent-lab/commit/3f98096f59c1451884068bd4bb6872891ba2a965))

- Cookiecutter template engine (2) ([#352](https://github.com/btech-software/agent-lab/pull/352),
  [`3f98096`](https://github.com/btech-software/agent-lab/commit/3f98096f59c1451884068bd4bb6872891ba2a965))

- Cookiecutter template engine (3) ([#352](https://github.com/btech-software/agent-lab/pull/352),
  [`3f98096`](https://github.com/btech-software/agent-lab/commit/3f98096f59c1451884068bd4bb6872891ba2a965))

- Cookiecutter template engine (4) ([#352](https://github.com/btech-software/agent-lab/pull/352),
  [`3f98096`](https://github.com/btech-software/agent-lab/commit/3f98096f59c1451884068bd4bb6872891ba2a965))

- Cookiecutter template engine (5) ([#352](https://github.com/btech-software/agent-lab/pull/352),
  [`3f98096`](https://github.com/btech-software/agent-lab/commit/3f98096f59c1451884068bd4bb6872891ba2a965))

- Cookiecutter template engine (6) ([#352](https://github.com/btech-software/agent-lab/pull/352),
  [`3f98096`](https://github.com/btech-software/agent-lab/commit/3f98096f59c1451884068bd4bb6872891ba2a965))

- Cookiecutter template engine (7) ([#352](https://github.com/btech-software/agent-lab/pull/352),
  [`3f98096`](https://github.com/btech-software/agent-lab/commit/3f98096f59c1451884068bd4bb6872891ba2a965))

- Library template 1 ([#352](https://github.com/btech-software/agent-lab/pull/352),
  [`3f98096`](https://github.com/btech-software/agent-lab/commit/3f98096f59c1451884068bd4bb6872891ba2a965))


## v1.11.0 (2026-07-17)

### Bug Fixes

- Library adjusts 2 -> additional decorators for dynamic registration
  ([#351](https://github.com/btech-software/agent-lab/pull/351),
  [`70064a2`](https://github.com/btech-software/agent-lab/commit/70064a27b189f27c38f53f1a8f3c3490510ce70e))

### Features

- Library refactoring (10) ([#351](https://github.com/btech-software/agent-lab/pull/351),
  [`70064a2`](https://github.com/btech-software/agent-lab/commit/70064a27b189f27c38f53f1a8f3c3490510ce70e))

- Library refactoring (8) ([#351](https://github.com/btech-software/agent-lab/pull/351),
  [`70064a2`](https://github.com/btech-software/agent-lab/commit/70064a27b189f27c38f53f1a8f3c3490510ce70e))

- Library refactoring (9) ([#351](https://github.com/btech-software/agent-lab/pull/351),
  [`70064a2`](https://github.com/btech-software/agent-lab/commit/70064a27b189f27c38f53f1a8f3c3490510ce70e))


## v1.10.0 (2026-07-16)

### Bug Fixes

- Documentation and notebooks adjusts ([#350](https://github.com/btech-software/agent-lab/pull/350),
  [`f9edc3a`](https://github.com/btech-software/agent-lab/commit/f9edc3a4fd3c7e5568af7986b4c10bee3da5bef9))

### Features

- Library refactoring (5) ([#350](https://github.com/btech-software/agent-lab/pull/350),
  [`f9edc3a`](https://github.com/btech-software/agent-lab/commit/f9edc3a4fd3c7e5568af7986b4c10bee3da5bef9))

- Library refactoring (6) ([#350](https://github.com/btech-software/agent-lab/pull/350),
  [`f9edc3a`](https://github.com/btech-software/agent-lab/commit/f9edc3a4fd3c7e5568af7986b4c10bee3da5bef9))

- Library refactoring (7) ([#350](https://github.com/btech-software/agent-lab/pull/350),
  [`f9edc3a`](https://github.com/btech-software/agent-lab/commit/f9edc3a4fd3c7e5568af7986b4c10bee3da5bef9))


## v1.9.0 (2026-07-15)

### Features

- Library mode 1 ([#349](https://github.com/btech-software/agent-lab/pull/349),
  [`f5e9b83`](https://github.com/btech-software/agent-lab/commit/f5e9b836af1359be775c7d4b2dcd5d5368995dfd))

- Library refactoring (1) ([#349](https://github.com/btech-software/agent-lab/pull/349),
  [`f5e9b83`](https://github.com/btech-software/agent-lab/commit/f5e9b836af1359be775c7d4b2dcd5d5368995dfd))

- Library refactoring (2) ([#349](https://github.com/btech-software/agent-lab/pull/349),
  [`f5e9b83`](https://github.com/btech-software/agent-lab/commit/f5e9b836af1359be775c7d4b2dcd5d5368995dfd))

- Library refactoring (3) ([#349](https://github.com/btech-software/agent-lab/pull/349),
  [`f5e9b83`](https://github.com/btech-software/agent-lab/commit/f5e9b836af1359be775c7d4b2dcd5d5368995dfd))

- Library refactoring (4) ([#349](https://github.com/btech-software/agent-lab/pull/349),
  [`f5e9b83`](https://github.com/btech-software/agent-lab/commit/f5e9b836af1359be775c7d4b2dcd5d5368995dfd))


## v1.8.0 (2026-07-15)

### Bug Fixes

- Linting adjusts ([#342](https://github.com/btech-software/agent-lab/pull/342),
  [`1f27d4c`](https://github.com/btech-software/agent-lab/commit/1f27d4c19af8a082f106d4c8b1cefd551854e0d4))

- Mcp interface updates (1) ([#342](https://github.com/btech-software/agent-lab/pull/342),
  [`1f27d4c`](https://github.com/btech-software/agent-lab/commit/1f27d4c19af8a082f106d4c8b1cefd551854e0d4))

- Q3 release 13 adjusts ([#348](https://github.com/btech-software/agent-lab/pull/348),
  [`a06a639`](https://github.com/btech-software/agent-lab/commit/a06a639a8f7d31dc5e6db85eeaba3523dadc0397))

- Release adjusts ([#348](https://github.com/btech-software/agent-lab/pull/348),
  [`a06a639`](https://github.com/btech-software/agent-lab/commit/a06a639a8f7d31dc5e6db85eeaba3523dadc0397))

- Release version updates ([#348](https://github.com/btech-software/agent-lab/pull/348),
  [`a06a639`](https://github.com/btech-software/agent-lab/commit/a06a639a8f7d31dc5e6db85eeaba3523dadc0397))

- Repository ownership migration (6) ([#342](https://github.com/btech-software/agent-lab/pull/342),
  [`1f27d4c`](https://github.com/btech-software/agent-lab/commit/1f27d4c19af8a082f106d4c8b1cefd551854e0d4))

### Features

- Improved mcp interface ([#342](https://github.com/btech-software/agent-lab/pull/342),
  [`1f27d4c`](https://github.com/btech-software/agent-lab/commit/1f27d4c19af8a082f106d4c8b1cefd551854e0d4))


## v1.7.6 (2026-07-13)

### Bug Fixes

- Ownership migration 3 ([#338](https://github.com/btech-software/agent-lab/pull/338),
  [`f0cfced`](https://github.com/btech-software/agent-lab/commit/f0cfced166e035b09d5d143ce36e48338792529e))

- Q3 release 10 -> precommit /sonar adjusts
  ([#338](https://github.com/btech-software/agent-lab/pull/338),
  [`f0cfced`](https://github.com/btech-software/agent-lab/commit/f0cfced166e035b09d5d143ce36e48338792529e))

- Repository ownership migration (2) ([#338](https://github.com/btech-software/agent-lab/pull/338),
  [`f0cfced`](https://github.com/btech-software/agent-lab/commit/f0cfced166e035b09d5d143ce36e48338792529e))

- Repository ownership migration (3) ([#338](https://github.com/btech-software/agent-lab/pull/338),
  [`f0cfced`](https://github.com/btech-software/agent-lab/commit/f0cfced166e035b09d5d143ce36e48338792529e))

- Repository ownership migration (4) ([#338](https://github.com/btech-software/agent-lab/pull/338),
  [`f0cfced`](https://github.com/btech-software/agent-lab/commit/f0cfced166e035b09d5d143ce36e48338792529e))

- Repository ownership migration (5) ([#341](https://github.com/btech-software/agent-lab/pull/341),
  [`1d111d0`](https://github.com/btech-software/agent-lab/commit/1d111d0e4a62c952fd15b4d61494a0a1e0624a06))

- Use logging.exception, tuple startswith, Optional type hints in repositories
  ([#338](https://github.com/btech-software/agent-lab/pull/338),
  [`f0cfced`](https://github.com/btech-software/agent-lab/commit/f0cfced166e035b09d5d143ce36e48338792529e))

- **charts**: Resources, disable SA token automount, pin images, Helm 3 capabilities
  ([#338](https://github.com/btech-software/agent-lab/pull/338),
  [`f0cfced`](https://github.com/btech-software/agent-lab/commit/f0cfced166e035b09d5d143ce36e48338792529e))

### Chores

- Remove legacy static_document dag ([#338](https://github.com/btech-software/agent-lab/pull/338),
  [`f0cfced`](https://github.com/btech-software/agent-lab/commit/f0cfced166e035b09d5d143ce36e48338792529e))

### Continuous Integration

- Pin GitHub Actions to full commit SHAs
  ([#338](https://github.com/btech-software/agent-lab/pull/338),
  [`f0cfced`](https://github.com/btech-software/agent-lab/commit/f0cfced166e035b09d5d143ce36e48338792529e))


## v1.7.5 (2026-07-13)

### Bug Fixes

- Repository ownership migration (1) ([#337](https://github.com/btech-software/agent-lab/pull/337),
  [`7481218`](https://github.com/btech-software/agent-lab/commit/748121843a277a322e450e37c5daae5287c2de31))


## v1.7.4 (2026-07-13)

### Bug Fixes

- Unit tests adjusts (3) ([#336](https://github.com/btech-software/agent-lab/pull/336),
  [`1e969d0`](https://github.com/btech-software/agent-lab/commit/1e969d0125b8da880f382302e64351cbb6edcb44))


## v1.7.3 (2026-07-13)

### Bug Fixes

- Q3 release 6 - unit tests updates and fixes
  ([#330](https://github.com/btech-software/agent-lab/pull/330),
  [`1cad6ae`](https://github.com/btech-software/agent-lab/commit/1cad6ae397c5772213bfe8c51985d8a6086fb3a8))

- Unit tests adjusts ([#330](https://github.com/btech-software/agent-lab/pull/330),
  [`1cad6ae`](https://github.com/btech-software/agent-lab/commit/1cad6ae397c5772213bfe8c51985d8a6086fb3a8))

- Unit tests adjusts (2) ([#330](https://github.com/btech-software/agent-lab/pull/330),
  [`1cad6ae`](https://github.com/btech-software/agent-lab/commit/1cad6ae397c5772213bfe8c51985d8a6086fb3a8))


## v1.7.2 (2026-07-12)

### Bug Fixes

- Q3 release 5 -> adjusts test env ([#329](https://github.com/btech-software/agent-lab/pull/329),
  [`ece7611`](https://github.com/btech-software/agent-lab/commit/ece7611e654a1f645432c6f603a06d5a849669cf))

- Removes unused env var ([#329](https://github.com/btech-software/agent-lab/pull/329),
  [`ece7611`](https://github.com/btech-software/agent-lab/commit/ece7611e654a1f645432c6f603a06d5a849669cf))

- Timeout guardrails ([#329](https://github.com/btech-software/agent-lab/pull/329),
  [`ece7611`](https://github.com/btech-software/agent-lab/commit/ece7611e654a1f645432c6f603a06d5a849669cf))


## v1.7.1 (2026-07-12)

### Bug Fixes

- Langfuse simulations (1) ([#328](https://github.com/btech-software/agent-lab/pull/328),
  [`e257b08`](https://github.com/btech-software/agent-lab/commit/e257b087369d3f26c4b15adfc1dc7ac6391c303c))

- Langfuse simulations (2) ([#328](https://github.com/btech-software/agent-lab/pull/328),
  [`e257b08`](https://github.com/btech-software/agent-lab/commit/e257b087369d3f26c4b15adfc1dc7ac6391c303c))

- Langwatch evaluations ([#328](https://github.com/btech-software/agent-lab/pull/328),
  [`e257b08`](https://github.com/btech-software/agent-lab/commit/e257b087369d3f26c4b15adfc1dc7ac6391c303c))

- Q3 release 4 -> langwatch and langfuse improved integration
  ([#328](https://github.com/btech-software/agent-lab/pull/328),
  [`e257b08`](https://github.com/btech-software/agent-lab/commit/e257b087369d3f26c4b15adfc1dc7ac6391c303c))

- Test model as env var ([#328](https://github.com/btech-software/agent-lab/pull/328),
  [`e257b08`](https://github.com/btech-software/agent-lab/commit/e257b087369d3f26c4b15adfc1dc7ac6391c303c))

- Test model setup ([#328](https://github.com/btech-software/agent-lab/pull/328),
  [`e257b08`](https://github.com/btech-software/agent-lab/commit/e257b087369d3f26c4b15adfc1dc7ac6391c303c))


## v1.7.0 (2026-07-10)

### Bug Fixes

- Adjusts simulation tests ([#327](https://github.com/btech-software/agent-lab/pull/327),
  [`eeacc01`](https://github.com/btech-software/agent-lab/commit/eeacc01d8c5415267e15416af01cafc3a3eab992))

- Adjusts simulation tests (2) ([#327](https://github.com/btech-software/agent-lab/pull/327),
  [`eeacc01`](https://github.com/btech-software/agent-lab/commit/eeacc01d8c5415267e15416af01cafc3a3eab992))

- App runtime warnings adjust ([#327](https://github.com/btech-software/agent-lab/pull/327),
  [`eeacc01`](https://github.com/btech-software/agent-lab/commit/eeacc01d8c5415267e15416af01cafc3a3eab992))

- Langfuse deployment adjusts ([#327](https://github.com/btech-software/agent-lab/pull/327),
  [`eeacc01`](https://github.com/btech-software/agent-lab/commit/eeacc01d8c5415267e15416af01cafc3a3eab992))

### Features

- Release q3 2: removes Ollama and Tavily ([#327](https://github.com/btech-software/agent-lab/pull/327),
  [`eeacc01`](https://github.com/btech-software/agent-lab/commit/eeacc01d8c5415267e15416af01cafc3a3eab992))

- Removes ollama runtime dependency ([#327](https://github.com/btech-software/agent-lab/pull/327),
  [`eeacc01`](https://github.com/btech-software/agent-lab/commit/eeacc01d8c5415267e15416af01cafc3a3eab992))

- Removes tavily runtime dependency ([#327](https://github.com/btech-software/agent-lab/pull/327),
  [`eeacc01`](https://github.com/btech-software/agent-lab/commit/eeacc01d8c5415267e15416af01cafc3a3eab992))


## v1.6.4 (2026-07-10)

### Bug Fixes

- Dependency injection instrumentation ([#325](https://github.com/btech-software/agent-lab/pull/325),
  [`dfd87a7`](https://github.com/btech-software/agent-lab/commit/dfd87a759cd69432b5ecc5bcc6a2dee029ddd0b5))

- Dependency injection instrumentation (2) ([#325](https://github.com/btech-software/agent-lab/pull/325),
  [`dfd87a7`](https://github.com/btech-software/agent-lab/commit/dfd87a759cd69432b5ecc5bcc6a2dee029ddd0b5))

- Dependency updates ([#325](https://github.com/btech-software/agent-lab/pull/325),
  [`dfd87a7`](https://github.com/btech-software/agent-lab/commit/dfd87a759cd69432b5ecc5bcc6a2dee029ddd0b5))

- Langfuse infrastructure ([#325](https://github.com/btech-software/agent-lab/pull/325),
  [`dfd87a7`](https://github.com/btech-software/agent-lab/commit/dfd87a759cd69432b5ecc5bcc6a2dee029ddd0b5))

- Langfuse keycloak realm sso ([#325](https://github.com/btech-software/agent-lab/pull/325),
  [`dfd87a7`](https://github.com/btech-software/agent-lab/commit/dfd87a759cd69432b5ecc5bcc6a2dee029ddd0b5))

- Langfuse keycloak realm sso account creation
  ([#325](https://github.com/btech-software/agent-lab/pull/325),
  [`dfd87a7`](https://github.com/btech-software/agent-lab/commit/dfd87a759cd69432b5ecc5bcc6a2dee029ddd0b5))

- Langfuse prototype ([#325](https://github.com/btech-software/agent-lab/pull/325),
  [`dfd87a7`](https://github.com/btech-software/agent-lab/commit/dfd87a759cd69432b5ecc5bcc6a2dee029ddd0b5))

- Langwatch instrumentation ([#325](https://github.com/btech-software/agent-lab/pull/325),
  [`dfd87a7`](https://github.com/btech-software/agent-lab/commit/dfd87a759cd69432b5ecc5bcc6a2dee029ddd0b5))

- Langwatch keycloak realm sso ([#325](https://github.com/btech-software/agent-lab/pull/325),
  [`dfd87a7`](https://github.com/btech-software/agent-lab/commit/dfd87a759cd69432b5ecc5bcc6a2dee029ddd0b5))

- Langwatch keycloak realm sso account creation
  ([#325](https://github.com/btech-software/agent-lab/pull/325),
  [`dfd87a7`](https://github.com/btech-software/agent-lab/commit/dfd87a759cd69432b5ecc5bcc6a2dee029ddd0b5))

- Q3 release 1 ([#325](https://github.com/btech-software/agent-lab/pull/325),
  [`dfd87a7`](https://github.com/btech-software/agent-lab/commit/dfd87a759cd69432b5ecc5bcc6a2dee029ddd0b5))

- Release pipeline adjust ([#326](https://github.com/btech-software/agent-lab/pull/326),
  [`60ff278`](https://github.com/btech-software/agent-lab/commit/60ff2781d1a9fc8e1490ebf84858948727d61ea0))

- Removes agent configurations ([#325](https://github.com/btech-software/agent-lab/pull/325),
  [`dfd87a7`](https://github.com/btech-software/agent-lab/commit/dfd87a759cd69432b5ecc5bcc6a2dee029ddd0b5))

- Upgrades dependencies ([#325](https://github.com/btech-software/agent-lab/pull/325),
  [`dfd87a7`](https://github.com/btech-software/agent-lab/commit/dfd87a759cd69432b5ecc5bcc6a2dee029ddd0b5))


## v1.6.3 (2026-05-29)

### Bug Fixes

- Project upgrade (2) ([#307](https://github.com/btech-software/agent-lab/pull/307),
  [`7d4676e`](https://github.com/btech-software/agent-lab/commit/7d4676ee00a569baeb49caf62dc2b3fb7a19f9f6))


## v1.6.2 (2026-05-29)

### Bug Fixes

- Project upgrade (1) ([#305](https://github.com/btech-software/agent-lab/pull/305),
  [`699e2d0`](https://github.com/btech-software/agent-lab/commit/699e2d07327e43af3d6c637d4b6038526ec6ec42))


## v1.6.1 (2026-04-14)

### Bug Fixes

- Mcp resource registry (1) ([#289](https://github.com/btech-software/agent-lab/pull/289),
  [`1256744`](https://github.com/btech-software/agent-lab/commit/1256744b0997a1b2c0bdf4bce1e39b9d5a6c5690))

- Projects updates (7) ([#289](https://github.com/btech-software/agent-lab/pull/289),
  [`1256744`](https://github.com/btech-software/agent-lab/commit/1256744b0997a1b2c0bdf4bce1e39b9d5a6c5690))

- Projects updates (8) ([#289](https://github.com/btech-software/agent-lab/pull/289),
  [`1256744`](https://github.com/btech-software/agent-lab/commit/1256744b0997a1b2c0bdf4bce1e39b9d5a6c5690))

- Projects updates (9) ([#289](https://github.com/btech-software/agent-lab/pull/289),
  [`1256744`](https://github.com/btech-software/agent-lab/commit/1256744b0997a1b2c0bdf4bce1e39b9d5a6c5690))

- Release fixes (1) ([#289](https://github.com/btech-software/agent-lab/pull/289),
  [`1256744`](https://github.com/btech-software/agent-lab/commit/1256744b0997a1b2c0bdf4bce1e39b9d5a6c5690))


## v1.6.0 (2026-04-10)

### Bug Fixes

- Projects updates ([#281](https://github.com/btech-software/agent-lab/pull/281),
  [`8ecd513`](https://github.com/btech-software/agent-lab/commit/8ecd513e6ba4763a5f3d07cf8e9689cb39c70cff))

- Projects updates (2) ([#281](https://github.com/btech-software/agent-lab/pull/281),
  [`8ecd513`](https://github.com/btech-software/agent-lab/commit/8ecd513e6ba4763a5f3d07cf8e9689cb39c70cff))

- Projects updates (3) ([#281](https://github.com/btech-software/agent-lab/pull/281),
  [`8ecd513`](https://github.com/btech-software/agent-lab/commit/8ecd513e6ba4763a5f3d07cf8e9689cb39c70cff))

- Projects updates (4) ([#281](https://github.com/btech-software/agent-lab/pull/281),
  [`8ecd513`](https://github.com/btech-software/agent-lab/commit/8ecd513e6ba4763a5f3d07cf8e9689cb39c70cff))

- Projects updates (5) ([#281](https://github.com/btech-software/agent-lab/pull/281),
  [`8ecd513`](https://github.com/btech-software/agent-lab/commit/8ecd513e6ba4763a5f3d07cf8e9689cb39c70cff))

- Projects updates (6) ([#281](https://github.com/btech-software/agent-lab/pull/281),
  [`8ecd513`](https://github.com/btech-software/agent-lab/commit/8ecd513e6ba4763a5f3d07cf8e9689cb39c70cff))

### Features

- Projects updates (1) ([#281](https://github.com/btech-software/agent-lab/pull/281),
  [`8ecd513`](https://github.com/btech-software/agent-lab/commit/8ecd513e6ba4763a5f3d07cf8e9689cb39c70cff))


## v1.5.6 (2026-03-07)

### Bug Fixes

- Fix elastic operator terraform setup ([#274](https://github.com/btech-software/agent-lab/pull/274),
  [`274c10c`](https://github.com/btech-software/agent-lab/commit/274c10c030a1a8fe1cf983ac2ebcd81f24b0efc5))

- Fix simulation test_react_rag_agent, minor updates
  ([#274](https://github.com/btech-software/agent-lab/pull/274),
  [`274c10c`](https://github.com/btech-software/agent-lab/commit/274c10c030a1a8fe1cf983ac2ebcd81f24b0efc5))

- Otel / traefik terraform setup ([#274](https://github.com/btech-software/agent-lab/pull/274),
  [`274c10c`](https://github.com/btech-software/agent-lab/commit/274c10c030a1a8fe1cf983ac2ebcd81f24b0efc5))

- Project update 07/03/26 ([#274](https://github.com/btech-software/agent-lab/pull/274),
  [`274c10c`](https://github.com/btech-software/agent-lab/commit/274c10c030a1a8fe1cf983ac2ebcd81f24b0efc5))

- Requirements updates ([#274](https://github.com/btech-software/agent-lab/pull/274),
  [`274c10c`](https://github.com/btech-software/agent-lab/commit/274c10c030a1a8fe1cf983ac2ebcd81f24b0efc5))

- Skill update ([#275](https://github.com/btech-software/agent-lab/pull/275),
  [`d92ccd5`](https://github.com/btech-software/agent-lab/commit/d92ccd5a8ee6cbea1e73da81a996f579638d7029))

- Skill update 2 ([#275](https://github.com/btech-software/agent-lab/pull/275),
  [`d92ccd5`](https://github.com/btech-software/agent-lab/commit/d92ccd5a8ee6cbea1e73da81a996f579638d7029))

- Software engineer skill ([#275](https://github.com/btech-software/agent-lab/pull/275),
  [`d92ccd5`](https://github.com/btech-software/agent-lab/commit/d92ccd5a8ee6cbea1e73da81a996f579638d7029))


## v1.5.5 (2026-02-25)

### Bug Fixes

- Adjusts project dependencies and redoc path
  ([#268](https://github.com/btech-software/agent-lab/pull/268),
  [`a8f6bea`](https://github.com/btech-software/agent-lab/commit/a8f6bea15798388bac6e05bc555b2d6991c9cc0c))

- Dependencies updates ([#268](https://github.com/btech-software/agent-lab/pull/268),
  [`a8f6bea`](https://github.com/btech-software/agent-lab/commit/a8f6bea15798388bac6e05bc555b2d6991c9cc0c))

- Elastic terraform update ([#268](https://github.com/btech-software/agent-lab/pull/268),
  [`a8f6bea`](https://github.com/btech-software/agent-lab/commit/a8f6bea15798388bac6e05bc555b2d6991c9cc0c))

- Langwatch terraform update ([#268](https://github.com/btech-software/agent-lab/pull/268),
  [`a8f6bea`](https://github.com/btech-software/agent-lab/commit/a8f6bea15798388bac6e05bc555b2d6991c9cc0c))

- Project dependencies update 24/02/26 ([#268](https://github.com/btech-software/agent-lab/pull/268),
  [`a8f6bea`](https://github.com/btech-software/agent-lab/commit/a8f6bea15798388bac6e05bc555b2d6991c9cc0c))


## v1.5.4 (2026-02-17)

### Bug Fixes

- Unit tests ([#263](https://github.com/btech-software/agent-lab/pull/263),
  [`781849a`](https://github.com/btech-software/agent-lab/commit/781849a96b25b541b88d23c17f13b33fa93cd1b0))

- Unit tests (2) ([#263](https://github.com/btech-software/agent-lab/pull/263),
  [`781849a`](https://github.com/btech-software/agent-lab/commit/781849a96b25b541b88d23c17f13b33fa93cd1b0))


## v1.5.3 (2026-02-12)

### Bug Fixes

- Adjusts for otel collector service 1 ([#258](https://github.com/btech-software/agent-lab/pull/258),
  [`a580b49`](https://github.com/btech-software/agent-lab/commit/a580b49989a55ebce6adc8a2d474e97617c03e48))

- Adjusts for otel collector service 2 ([#258](https://github.com/btech-software/agent-lab/pull/258),
  [`a580b49`](https://github.com/btech-software/agent-lab/commit/a580b49989a55ebce6adc8a2d474e97617c03e48))

- Removes vulnerable bash execution 1 ([#258](https://github.com/btech-software/agent-lab/pull/258),
  [`a580b49`](https://github.com/btech-software/agent-lab/commit/a580b49989a55ebce6adc8a2d474e97617c03e48))

- Removes vulnerable bash execution 2 ([#258](https://github.com/btech-software/agent-lab/pull/258),
  [`a580b49`](https://github.com/btech-software/agent-lab/commit/a580b49989a55ebce6adc8a2d474e97617c03e48))

- Removes vulnerable PythonREPL 1 ([#258](https://github.com/btech-software/agent-lab/pull/258),
  [`a580b49`](https://github.com/btech-software/agent-lab/commit/a580b49989a55ebce6adc8a2d474e97617c03e48))

- Removes vulnerable PythonREPL 2 ([#258](https://github.com/btech-software/agent-lab/pull/258),
  [`a580b49`](https://github.com/btech-software/agent-lab/commit/a580b49989a55ebce6adc8a2d474e97617c03e48))


## v1.5.2 (2026-02-12)

### Bug Fixes

- Fixes CI 1
  ([`09680de`](https://github.com/btech-software/agent-lab/commit/09680defedf7f6c2730eef89a93e15acf902568a))

- Fixes CI 2
  ([`319f15f`](https://github.com/btech-software/agent-lab/commit/319f15f3970d462d029095c58610e271082d3304))

- Fixes CI 3
  ([`45a0de3`](https://github.com/btech-software/agent-lab/commit/45a0de31eb8da91b9881d306e062dd892dd49956))

- Fixes sonar reported issues 1 ([#257](https://github.com/btech-software/agent-lab/pull/257),
  [`b2da9c2`](https://github.com/btech-software/agent-lab/commit/b2da9c2ba255408faf4a85b834b295aaefe57bfa))

- Project ci adjusts 1 ([#256](https://github.com/btech-software/agent-lab/pull/256),
  [`4d677a6`](https://github.com/btech-software/agent-lab/commit/4d677a65976ce0b9082087e276ac9792ffb72ace))

- Project setup adjusts 1 ([#256](https://github.com/btech-software/agent-lab/pull/256),
  [`4d677a6`](https://github.com/btech-software/agent-lab/commit/4d677a65976ce0b9082087e276ac9792ffb72ace))

- Project setup adjusts 2 ([#256](https://github.com/btech-software/agent-lab/pull/256),
  [`4d677a6`](https://github.com/btech-software/agent-lab/commit/4d677a65976ce0b9082087e276ac9792ffb72ace))


## v1.5.1 (2026-02-06)

### Bug Fixes

- Claude adjusts 1 ([#250](https://github.com/btech-software/agent-lab/pull/250),
  [`65fcca9`](https://github.com/btech-software/agent-lab/commit/65fcca994bffec57f553cbb75cffbe285ecd8c1b))

- Claude adjusts 2 ([#250](https://github.com/btech-software/agent-lab/pull/250),
  [`65fcca9`](https://github.com/btech-software/agent-lab/commit/65fcca994bffec57f553cbb75cffbe285ecd8c1b))

- Claude adjusts 3: swagger docs adjusts ([#250](https://github.com/btech-software/agent-lab/pull/250),
  [`65fcca9`](https://github.com/btech-software/agent-lab/commit/65fcca994bffec57f553cbb75cffbe285ecd8c1b))

- Claude adjusts 4: notebooks adjusts ([#250](https://github.com/btech-software/agent-lab/pull/250),
  [`65fcca9`](https://github.com/btech-software/agent-lab/commit/65fcca994bffec57f553cbb75cffbe285ecd8c1b))

- Documentation updates ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Libs upgrade 1 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Notebooks testing ([#250](https://github.com/btech-software/agent-lab/pull/250),
  [`65fcca9`](https://github.com/btech-software/agent-lab/commit/65fcca994bffec57f553cbb75cffbe285ecd8c1b))

- Runtime adjusts 1 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Runtime adjusts 10 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Runtime adjusts 11 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Runtime adjusts 12 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Runtime adjusts 2 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Runtime adjusts 3 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Runtime adjusts 4 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Runtime adjusts 5 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Runtime adjusts 6 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Runtime adjusts 7 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Runtime adjusts 8 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Runtime adjusts 9 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 01 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 02 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 03 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 04 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 05 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 06 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 07 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 08 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 09 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 10 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 11 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 12 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 13 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 14 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 15 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 16 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 17 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 18 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 19 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 20 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 21 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 22 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 23 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 24 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 25 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 26 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 27 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 28 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 29 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Terraform setup scripts 30 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Tests adjusts 1 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Tests adjusts 10 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Tests adjusts 11 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Tests adjusts 12 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Tests adjusts 13 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Tests adjusts 2 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Tests adjusts 3 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Tests adjusts 4 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Tests adjusts 5 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Tests adjusts 6 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Tests adjusts 7 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Tests adjusts 8 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))

- Tests adjusts 9 ([#249](https://github.com/btech-software/agent-lab/pull/249),
  [`b3d16f3`](https://github.com/btech-software/agent-lab/commit/b3d16f345ee57d0e6b79ef3b93d94e7a12da30de))


## v1.5.0 (2025-10-12)

### Features

- Agent testing refactoring (1) ([#239](https://github.com/btech-software/agent-lab/pull/239),
  [`139e42e`](https://github.com/btech-software/agent-lab/commit/139e42e8dca96c02a654c77d91d0cc63d1806ce2))

- Agent testing refactoring (2) ([#239](https://github.com/btech-software/agent-lab/pull/239),
  [`139e42e`](https://github.com/btech-software/agent-lab/commit/139e42e8dca96c02a654c77d91d0cc63d1806ce2))

- Agent testing refactoring (3) ([#239](https://github.com/btech-software/agent-lab/pull/239),
  [`139e42e`](https://github.com/btech-software/agent-lab/commit/139e42e8dca96c02a654c77d91d0cc63d1806ce2))

- Agent testing refactoring (4) ([#239](https://github.com/btech-software/agent-lab/pull/239),
  [`139e42e`](https://github.com/btech-software/agent-lab/commit/139e42e8dca96c02a654c77d91d0cc63d1806ce2))

- Sonar issues (1) ([#239](https://github.com/btech-software/agent-lab/pull/239),
  [`139e42e`](https://github.com/btech-software/agent-lab/commit/139e42e8dca96c02a654c77d91d0cc63d1806ce2))

- Sonar issues (2) ([#239](https://github.com/btech-software/agent-lab/pull/239),
  [`139e42e`](https://github.com/btech-software/agent-lab/commit/139e42e8dca96c02a654c77d91d0cc63d1806ce2))

- Updates dependencies (1) ([#239](https://github.com/btech-software/agent-lab/pull/239),
  [`139e42e`](https://github.com/btech-software/agent-lab/commit/139e42e8dca96c02a654c77d91d0cc63d1806ce2))

- Updates documentation ([#239](https://github.com/btech-software/agent-lab/pull/239),
  [`139e42e`](https://github.com/btech-software/agent-lab/commit/139e42e8dca96c02a654c77d91d0cc63d1806ce2))

- Updates documentation (2) ([#239](https://github.com/btech-software/agent-lab/pull/239),
  [`139e42e`](https://github.com/btech-software/agent-lab/commit/139e42e8dca96c02a654c77d91d0cc63d1806ce2))


## v1.4.5 (2025-10-05)

### Bug Fixes

- Documentation MCP notebook reference ([#233](https://github.com/btech-software/agent-lab/pull/233),
  [`2c286e7`](https://github.com/btech-software/agent-lab/commit/2c286e7f1f655b55e4e510a5fe43944f141ddc3c))

- Removes frontend code ([#233](https://github.com/btech-software/agent-lab/pull/233),
  [`2c286e7`](https://github.com/btech-software/agent-lab/commit/2c286e7f1f655b55e4e510a5fe43944f141ddc3c))

- Researcher guide documentation ([#233](https://github.com/btech-software/agent-lab/pull/233),
  [`2c286e7`](https://github.com/btech-software/agent-lab/commit/2c286e7f1f655b55e4e510a5fe43944f141ddc3c))

- Update test_audio_azure_entra_id_voice_memos_agent.py
  ([`4236771`](https://github.com/btech-software/agent-lab/commit/42367710274eed9ac6f93799bee67831a0bd5ca4))


## v1.4.4 (2025-09-14)

### Bug Fixes

- Introduces scenario testing ([#223](https://github.com/btech-software/agent-lab/pull/223),
  [`61f82b7`](https://github.com/btech-software/agent-lab/commit/61f82b79427758c8b8d771236d01dee8f5034b9b))

- Introduces scenario testing (2) ([#223](https://github.com/btech-software/agent-lab/pull/223),
  [`61f82b7`](https://github.com/btech-software/agent-lab/commit/61f82b79427758c8b8d771236d01dee8f5034b9b))

- Introduces scenario testing (3) ([#223](https://github.com/btech-software/agent-lab/pull/223),
  [`61f82b7`](https://github.com/btech-software/agent-lab/commit/61f82b79427758c8b8d771236d01dee8f5034b9b))

- Upgrades dependencies and doc ([#223](https://github.com/btech-software/agent-lab/pull/223),
  [`61f82b7`](https://github.com/btech-software/agent-lab/commit/61f82b79427758c8b8d771236d01dee8f5034b9b))


## v1.4.3 (2025-09-07)

### Bug Fixes

- Access token per test ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Adjust broken link ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Adjust builder method for chat_openai / browseruse
  ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Adjust unit test for a supported model ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Adjusts audio language model ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Adjusts audio language model, compatible with chat completions api
  ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Adjusts audio language model, compatible with chat completions api and cost effective
  ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Adjusts broken link (2) ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Adjusts browser tool call ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Adjusts first batch of notebooks ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Adjusts react rag notebook ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Adjusts react rag notebook (2) ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Adjusts vision document notebook ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Audio assistant notebooks ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Audio assistant notebooks (2) ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Audio assistant notebooks (3) ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Browser notebook execution ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Cdp setup unit test ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Cdp setup unit test (2) ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Cdp setup unit test removed skip decorator
  ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Headless-shell container as cdp (1) ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Introduces headless-shell container ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Introduces new cdp service in kubernetes ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Mcp client openai notebook ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Skips flacky test ([#216](https://github.com/btech-software/agent-lab/pull/216),
  [`eb1b958`](https://github.com/btech-software/agent-lab/commit/eb1b958c6c17ab230058279d2218322eb86ded2a))

- Splits coder and researcher notebooks ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Updates documentation ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Updates MCP documentation ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Updates sonar scanner version ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))

- Voice assistant notebook ([#215](https://github.com/btech-software/agent-lab/pull/215),
  [`cc64447`](https://github.com/btech-software/agent-lab/commit/cc64447a3a9ae2ba11364f904ce98edc1f4cc527))


## v1.4.2 (2025-08-30)

### Bug Fixes

- Adjusts build script ([#213](https://github.com/btech-software/agent-lab/pull/213),
  [`b4810db`](https://github.com/btech-software/agent-lab/commit/b4810db0265c1760d86d035e7d1420f1f903be23))

- Adjusts build script (2) ([#213](https://github.com/btech-software/agent-lab/pull/213),
  [`b4810db`](https://github.com/btech-software/agent-lab/commit/b4810db0265c1760d86d035e7d1420f1f903be23))

- Adjusts models ([#213](https://github.com/btech-software/agent-lab/pull/213),
  [`b4810db`](https://github.com/btech-software/agent-lab/commit/b4810db0265c1760d86d035e7d1420f1f903be23))

- Adjusts models and build script ([#213](https://github.com/btech-software/agent-lab/pull/213),
  [`b4810db`](https://github.com/btech-software/agent-lab/commit/b4810db0265c1760d86d035e7d1420f1f903be23))

- Adjusts researcher knowledge base tool call
  ([#213](https://github.com/btech-software/agent-lab/pull/213),
  [`b4810db`](https://github.com/btech-software/agent-lab/commit/b4810db0265c1760d86d035e7d1420f1f903be23))

- Couple of improvements for traces collection
  ([#213](https://github.com/btech-software/agent-lab/pull/213),
  [`b4810db`](https://github.com/btech-software/agent-lab/commit/b4810db0265c1760d86d035e7d1420f1f903be23))


## v1.4.1 (2025-08-09)

### Bug Fixes

- Adds non numeric chars for schema / id ([#204](https://github.com/btech-software/agent-lab/pull/204),
  [`82d0e5a`](https://github.com/btech-software/agent-lab/commit/82d0e5a9a3a615e58bcb6d6917a7a9dc6d991715))

- Adjusts sonar issues ([#204](https://github.com/btech-software/agent-lab/pull/204),
  [`82d0e5a`](https://github.com/btech-software/agent-lab/commit/82d0e5a9a3a615e58bcb6d6917a7a9dc6d991715))

- Authenticated integration tests ([#204](https://github.com/btech-software/agent-lab/pull/204),
  [`82d0e5a`](https://github.com/btech-software/agent-lab/commit/82d0e5a9a3a615e58bcb6d6917a7a9dc6d991715))

- Integration tests with auth support (1) ([#204](https://github.com/btech-software/agent-lab/pull/204),
  [`82d0e5a`](https://github.com/btech-software/agent-lab/commit/82d0e5a9a3a615e58bcb6d6917a7a9dc6d991715))

- Introduces /auth/login /auth/renew endpoints, mcp security
  ([#204](https://github.com/btech-software/agent-lab/pull/204),
  [`82d0e5a`](https://github.com/btech-software/agent-lab/commit/82d0e5a9a3a615e58bcb6d6917a7a9dc6d991715))

- Unit tests auth endpoints (1) ([#204](https://github.com/btech-software/agent-lab/pull/204),
  [`82d0e5a`](https://github.com/btech-software/agent-lab/commit/82d0e5a9a3a615e58bcb6d6917a7a9dc6d991715))

- Upgrades dependencies ([#204](https://github.com/btech-software/agent-lab/pull/204),
  [`82d0e5a`](https://github.com/btech-software/agent-lab/commit/82d0e5a9a3a615e58bcb6d6917a7a9dc6d991715))


## v1.4.0 (2025-08-02)

### Features

- Adds non numeric chars for schema / id ([#198](https://github.com/btech-software/agent-lab/pull/198),
  [`6b9ec24`](https://github.com/btech-software/agent-lab/commit/6b9ec24bd49e6ca5cfa17955b9faf0d0bb1dc79b))


## v1.3.0 (2025-08-01)

### Features

- Adjusts tst database setup ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Documents keycloak installation with cert-manager
  ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Dynamic schema change ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Dynamic schema change (10) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Dynamic schema change (11) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Dynamic schema change (12) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Dynamic schema change (2) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Dynamic schema change (3) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Dynamic schema change (4) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Dynamic schema change (5) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Dynamic schema change (6) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Dynamic schema change (7) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Dynamic schema change (8) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Dynamic schema change (9) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Keycloak deployment doc (1) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Keycloak middleware load (2) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Keycloak middleware load (3) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Prototypes keycloak middleware (1) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Prototypes keycloak middleware (2) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Simplifies user mapping ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Updates charset-normalizer compatible version
  ([`d119643`](https://github.com/btech-software/agent-lab/commit/d119643ebb76a908fac0a82628422201be2b4e32))

- Updates charts doc with namaspace (1) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Updates charts doc with namaspace (2) ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Updates charts properties ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Updates doc with keycloak initial setup ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))

- Updates libs and dependencies ([#197](https://github.com/btech-software/agent-lab/pull/197),
  [`d4e8f96`](https://github.com/btech-software/agent-lab/commit/d4e8f9629a3c42a4c74122321603c21ba69dcb01))


## v1.2.3 (2025-07-17)

### Bug Fixes

- Fast voice memos agent (1) ([#188](https://github.com/btech-software/agent-lab/pull/188),
  [`83278b4`](https://github.com/btech-software/agent-lab/commit/83278b42d191c5a162747165972f53b5eb748eae))

- Fast voice memos agent (2) ([#188](https://github.com/btech-software/agent-lab/pull/188),
  [`83278b4`](https://github.com/btech-software/agent-lab/commit/83278b42d191c5a162747165972f53b5eb748eae))

- Fast voice memos agent (3) ([#188](https://github.com/btech-software/agent-lab/pull/188),
  [`83278b4`](https://github.com/btech-software/agent-lab/commit/83278b42d191c5a162747165972f53b5eb748eae))

- Fast voice memos agent (4) ([#188](https://github.com/btech-software/agent-lab/pull/188),
  [`83278b4`](https://github.com/btech-software/agent-lab/commit/83278b42d191c5a162747165972f53b5eb748eae))

- Fast voice memos agent (5) ([#188](https://github.com/btech-software/agent-lab/pull/188),
  [`83278b4`](https://github.com/btech-software/agent-lab/commit/83278b42d191c5a162747165972f53b5eb748eae))

- Fast voice memos agent (6) ([#188](https://github.com/btech-software/agent-lab/pull/188),
  [`83278b4`](https://github.com/btech-software/agent-lab/commit/83278b42d191c5a162747165972f53b5eb748eae))

- Upgrades dependencies ([#188](https://github.com/btech-software/agent-lab/pull/188),
  [`83278b4`](https://github.com/btech-software/agent-lab/commit/83278b42d191c5a162747165972f53b5eb748eae))


## v1.2.2 (2025-07-11)

### Bug Fixes

- Upgrades dependencies ([#182](https://github.com/btech-software/agent-lab/pull/182),
  [`152a0ab`](https://github.com/btech-software/agent-lab/commit/152a0ab9efc4c453219523900788ab43dd74f576))


## v1.2.1 (2025-07-03)

### Bug Fixes

- Sonar issues ([#176](https://github.com/btech-software/agent-lab/pull/176),
  [`c3e22a6`](https://github.com/btech-software/agent-lab/commit/c3e22a66f7fb0c0b93b4ddb140d1b6167a3221c8))

- Upgrades dependencies ([#176](https://github.com/btech-software/agent-lab/pull/176),
  [`c3e22a6`](https://github.com/btech-software/agent-lab/commit/c3e22a66f7fb0c0b93b4ddb140d1b6167a3221c8))


## v1.2.0 (2025-06-27)

### Features

- Add MCP Inspector Demo section and accompanying GIF
  ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Add PostgreSQL access instructions and Vault setup documentation
  ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Add reference to MCP guide in README for additional details
  ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Add setup instructions for Elastic Kubernetes Cluster (ECK) to enhance observability
  ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Additional documentation ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Additional documentation (dev -> domain) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Additional documentation (dev / 1) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Additional documentation (dev / 2) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Additional documentation (dev / 3) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Additional documentation (dev / 4) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Additional documentation (dev / 5) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Additional documentation (dev / 6) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Additional documentation (dev / 7) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Additional documentation (dev / 8) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Additional documentation (dev / 9) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Additional documentation (grafana/opensearch)
  ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Additional documentation resources ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Adjusts doc for dev ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Adjusts doc for domain model ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Adjusts in doc ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Adjusts readme ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Adjusts readme (charts / 2) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Adjusts readme (charts / 3) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Adjusts readme (charts / 4) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Adjusts readme (charts / 5) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Adjusts readme (charts) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Adjusts readme (otel) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Adjusts readme (tests) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Adjusts readme (vault) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Adjusts readme priority ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Charts cert manager section ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Clarifications dev guide ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Data-prepper healthcheck script ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Documentation links for in depth features
  ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Enhance documentation with additional images and formatting for clarity
  ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Enhance documentation with MCP Server details and Claude Desktop integration
  ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Enhance MCP documentation with demo instructions and images
  ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Grafana observability stack ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Logging middleware and adjusts in doc ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Otel demos ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Readme adjusts ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Readme adjusts (1) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Readme adjusts (2) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Readme adjusts (3) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Readme adjusts (4) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Readme adjusts (5) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Readme adjusts (7) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Readme adjusts (8) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Readme adjusts (9) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Readme adjusts (?) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Readme documentation (mcp) ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Refactoring compose file for opensearch ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Update CHARTS.md and add Docker Desktop setup instructions
  ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Update demo images in documentation and skip browser test
  ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))

- Update README and CHARTS documentation for PostgreSQL and Redis setup
  ([#171](https://github.com/btech-software/agent-lab/pull/171),
  [`48ac05b`](https://github.com/btech-software/agent-lab/commit/48ac05b19a8ba1405a0a64066007e18eddca41d5))


## v1.1.1 (2025-06-11)

### Bug Fixes

- Adjust ollama endpoint for experiment utils
  ([#164](https://github.com/btech-software/agent-lab/pull/164),
  [`c8b0683`](https://github.com/btech-software/agent-lab/commit/c8b06839bd6a696ec11ccdda7ca3f5eca92342d5))

- Adjust regex pattern for model tags ([#164](https://github.com/btech-software/agent-lab/pull/164),
  [`c8b0683`](https://github.com/btech-software/agent-lab/commit/c8b06839bd6a696ec11ccdda7ca3f5eca92342d5))

- Adjusts errors from previous release ([#164](https://github.com/btech-software/agent-lab/pull/164),
  [`c8b0683`](https://github.com/btech-software/agent-lab/commit/c8b06839bd6a696ec11ccdda7ca3f5eca92342d5))

- Adjusts tavily env var setup during runtime
  ([#164](https://github.com/btech-software/agent-lab/pull/164),
  [`c8b0683`](https://github.com/btech-software/agent-lab/commit/c8b06839bd6a696ec11ccdda7ca3f5eca92342d5))

- Updates libraries ([#164](https://github.com/btech-software/agent-lab/pull/164),
  [`c8b0683`](https://github.com/btech-software/agent-lab/commit/c8b06839bd6a696ec11ccdda7ca3f5eca92342d5))

- Updates libraries pipeline ([#164](https://github.com/btech-software/agent-lab/pull/164),
  [`c8b0683`](https://github.com/btech-software/agent-lab/commit/c8b06839bd6a696ec11ccdda7ca3f5eca92342d5))


## v1.1.0 (2025-06-08)

### Features

- Additional test llm endpoint ([#157](https://github.com/btech-software/agent-lab/pull/157),
  [`68f4f03`](https://github.com/btech-software/agent-lab/commit/68f4f033f2b9973fc95f8c4d29194686a143a8a5))

- Cleanup agents endpoint ([#157](https://github.com/btech-software/agent-lab/pull/157),
  [`68f4f03`](https://github.com/btech-software/agent-lab/commit/68f4f033f2b9973fc95f8c4d29194686a143a8a5))

- Cleanup attachments endpoint ([#157](https://github.com/btech-software/agent-lab/pull/157),
  [`68f4f03`](https://github.com/btech-software/agent-lab/commit/68f4f033f2b9973fc95f8c4d29194686a143a8a5))

- Cleanup integrations endpoint ([#157](https://github.com/btech-software/agent-lab/pull/157),
  [`68f4f03`](https://github.com/btech-software/agent-lab/commit/68f4f033f2b9973fc95f8c4d29194686a143a8a5))

- Cleanup llms endpoint ([#157](https://github.com/btech-software/agent-lab/pull/157),
  [`68f4f03`](https://github.com/btech-software/agent-lab/commit/68f4f033f2b9973fc95f8c4d29194686a143a8a5))

- Cleanup messages endpoint ([#157](https://github.com/btech-software/agent-lab/pull/157),
  [`68f4f03`](https://github.com/btech-software/agent-lab/commit/68f4f033f2b9973fc95f8c4d29194686a143a8a5))

- Code cleanup ([#157](https://github.com/btech-software/agent-lab/pull/157),
  [`68f4f03`](https://github.com/btech-software/agent-lab/commit/68f4f033f2b9973fc95f8c4d29194686a143a8a5))

- Code formatting ([#157](https://github.com/btech-software/agent-lab/pull/157),
  [`68f4f03`](https://github.com/btech-software/agent-lab/commit/68f4f033f2b9973fc95f8c4d29194686a143a8a5))

- Improves swagger doc and build env ([#157](https://github.com/btech-software/agent-lab/pull/157),
  [`68f4f03`](https://github.com/btech-software/agent-lab/commit/68f4f033f2b9973fc95f8c4d29194686a143a8a5))

- Mcp server implementation 1 ([#157](https://github.com/btech-software/agent-lab/pull/157),
  [`68f4f03`](https://github.com/btech-software/agent-lab/commit/68f4f033f2b9973fc95f8c4d29194686a143a8a5))

- Prototypes mcp server implementation ([#157](https://github.com/btech-software/agent-lab/pull/157),
  [`68f4f03`](https://github.com/btech-software/agent-lab/commit/68f4f033f2b9973fc95f8c4d29194686a143a8a5))

- Prototypes mcp server with fastapi-mcp ([#157](https://github.com/btech-software/agent-lab/pull/157),
  [`68f4f03`](https://github.com/btech-software/agent-lab/commit/68f4f033f2b9973fc95f8c4d29194686a143a8a5))


## v1.0.2 (2025-06-04)

### Bug Fixes

- Docker image adjusts ([#155](https://github.com/btech-software/agent-lab/pull/155),
  [`29da207`](https://github.com/btech-software/agent-lab/commit/29da2074012976b44cd740cd258769e2dd480ab0))


## v1.0.1 (2025-06-03)

### Bug Fixes

- Adjusts build dependencies ([#154](https://github.com/btech-software/agent-lab/pull/154),
  [`871beaf`](https://github.com/btech-software/agent-lab/commit/871beaf5ac8c61e45bd1dc09abea45bc34891af6))

- Adjusts build dependencies (@) ([#154](https://github.com/btech-software/agent-lab/pull/154),
  [`871beaf`](https://github.com/btech-software/agent-lab/commit/871beaf5ac8c61e45bd1dc09abea45bc34891af6))

- Adjusts dockerfile ([#154](https://github.com/btech-software/agent-lab/pull/154),
  [`871beaf`](https://github.com/btech-software/agent-lab/commit/871beaf5ac8c61e45bd1dc09abea45bc34891af6))

- Upgrades libraries and app title / version
  ([#154](https://github.com/btech-software/agent-lab/pull/154),
  [`871beaf`](https://github.com/btech-software/agent-lab/commit/871beaf5ac8c61e45bd1dc09abea45bc34891af6))


## v1.0.0 (2025-05-25)

### Bug Fixes

- Fix application initialization dependencies and container setup
  ([`d3349de`](https://github.com/btech-software/agent-lab/commit/d3349de17e70107ad93c20806acfda9e8fefc1e8))

- Loads xai chat model and adjusts on docker image build
  ([`d3349de`](https://github.com/btech-software/agent-lab/commit/d3349de17e70107ad93c20806acfda9e8fefc1e8))

- Moves tavily keys to vault and refactor constructor methods
  ([`d3349de`](https://github.com/btech-software/agent-lab/commit/d3349de17e70107ad93c20806acfda9e8fefc1e8))

- Updates libraries
  ([`d3349de`](https://github.com/btech-software/agent-lab/commit/d3349de17e70107ad93c20806acfda9e8fefc1e8))


## v0.3.0 (2025-05-23)

### Bug Fixes

- Linting error on log message ([#145](https://github.com/btech-software/agent-lab/pull/145),
  [`1a877f8`](https://github.com/btech-software/agent-lab/commit/1a877f82b31d63597b3bbad1a88a1b48e7e73a01))

- Return types adjust ([#145](https://github.com/btech-software/agent-lab/pull/145),
  [`1a877f8`](https://github.com/btech-software/agent-lab/commit/1a877f82b31d63597b3bbad1a88a1b48e7e73a01))

### Features

- Notification service calls for agreement planner
  ([#145](https://github.com/btech-software/agent-lab/pull/145),
  [`1a877f8`](https://github.com/btech-software/agent-lab/commit/1a877f82b31d63597b3bbad1a88a1b48e7e73a01))

- Notification service calls for general agent
  ([#145](https://github.com/btech-software/agent-lab/pull/145),
  [`1a877f8`](https://github.com/btech-software/agent-lab/commit/1a877f82b31d63597b3bbad1a88a1b48e7e73a01))

- Notification service calls for vision document and adaptive rag agents
  ([#145](https://github.com/btech-software/agent-lab/pull/145),
  [`1a877f8`](https://github.com/btech-software/agent-lab/commit/1a877f82b31d63597b3bbad1a88a1b48e7e73a01))

- Notification service calls for voice memos agent
  ([#145](https://github.com/btech-software/agent-lab/pull/145),
  [`1a877f8`](https://github.com/btech-software/agent-lab/commit/1a877f82b31d63597b3bbad1a88a1b48e7e73a01))

- Redis application setup ([#145](https://github.com/btech-software/agent-lab/pull/145),
  [`1a877f8`](https://github.com/btech-software/agent-lab/commit/1a877f82b31d63597b3bbad1a88a1b48e7e73a01))

- Refactors supervised workflow base class, decouples chain methods
  ([#145](https://github.com/btech-software/agent-lab/pull/145),
  [`1a877f8`](https://github.com/btech-software/agent-lab/commit/1a877f82b31d63597b3bbad1a88a1b48e7e73a01))

- Support to task status notification for long running requests
  ([#145](https://github.com/btech-software/agent-lab/pull/145),
  [`1a877f8`](https://github.com/btech-software/agent-lab/commit/1a877f82b31d63597b3bbad1a88a1b48e7e73a01))

- Task notification service for browser tool call
  ([#145](https://github.com/btech-software/agent-lab/pull/145),
  [`1a877f8`](https://github.com/btech-software/agent-lab/commit/1a877f82b31d63597b3bbad1a88a1b48e7e73a01))

- Task notification service on top of redis pub sub
  ([#145](https://github.com/btech-software/agent-lab/pull/145),
  [`1a877f8`](https://github.com/btech-software/agent-lab/commit/1a877f82b31d63597b3bbad1a88a1b48e7e73a01))

- Updates depdendencies ([#145](https://github.com/btech-software/agent-lab/pull/145),
  [`1a877f8`](https://github.com/btech-software/agent-lab/commit/1a877f82b31d63597b3bbad1a88a1b48e7e73a01))

- Websocket endpoint subscribing to redis channel
  ([#145](https://github.com/btech-software/agent-lab/pull/145),
  [`1a877f8`](https://github.com/btech-software/agent-lab/commit/1a877f82b31d63597b3bbad1a88a1b48e7e73a01))


## v0.2.14 (2025-05-18)

### Bug Fixes

- Adjusts image sign command ([#139](https://github.com/btech-software/agent-lab/pull/139),
  [`8bfce75`](https://github.com/btech-software/agent-lab/commit/8bfce754b10cce6e4ec08ff2be8bf20c468a2d9a))


## v0.2.13 (2025-05-18)

### Bug Fixes

- Adjusts image sign command (7) ([#138](https://github.com/btech-software/agent-lab/pull/138),
  [`89d7019`](https://github.com/btech-software/agent-lab/commit/89d7019679f4d79cfabd77973a74979cefa9ba40))


## v0.2.12 (2025-05-18)

### Bug Fixes

- Adjust build pipeline, avoid extra build ([#137](https://github.com/btech-software/agent-lab/pull/137),
  [`b6f15ee`](https://github.com/btech-software/agent-lab/commit/b6f15ee8ef59ea5072c8ae683570b596a673287c))

- Adjusts image sign command (6) ([#137](https://github.com/btech-software/agent-lab/pull/137),
  [`b6f15ee`](https://github.com/btech-software/agent-lab/commit/b6f15ee8ef59ea5072c8ae683570b596a673287c))

- Fix/release 2 adjusts docker image auditing 6
  ([#137](https://github.com/btech-software/agent-lab/pull/137),
  [`b6f15ee`](https://github.com/btech-software/agent-lab/commit/b6f15ee8ef59ea5072c8ae683570b596a673287c))


## v0.2.11 (2025-05-18)

### Bug Fixes

- Adjusts image sign command (5) ([#136](https://github.com/btech-software/agent-lab/pull/136),
  [`40ce3f4`](https://github.com/btech-software/agent-lab/commit/40ce3f493295bbdefd21c1fc4971007e624f7d31))


## v0.2.10 (2025-05-18)

### Bug Fixes

- Adjusts image sign command (4) ([#135](https://github.com/btech-software/agent-lab/pull/135),
  [`92f511d`](https://github.com/btech-software/agent-lab/commit/92f511dc74ed0089227adb2aec4307a17c52f9a5))


## v0.2.9 (2025-05-18)

### Bug Fixes

- Adjusts image sign command (3) ([#134](https://github.com/btech-software/agent-lab/pull/134),
  [`517c532`](https://github.com/btech-software/agent-lab/commit/517c532e54284afe0317d081bc2a18e3c2df34e4))


## v0.2.8 (2025-05-18)

### Bug Fixes

- Adjusts image sign command (2) ([#133](https://github.com/btech-software/agent-lab/pull/133),
  [`dafb6a2`](https://github.com/btech-software/agent-lab/commit/dafb6a2e53a3be0b4256999f67bd61151bbfed3b))


## v0.2.7 (2025-05-18)

### Bug Fixes

- Adjusts image sign command ([#132](https://github.com/btech-software/agent-lab/pull/132),
  [`8438aa0`](https://github.com/btech-software/agent-lab/commit/8438aa06aa9734bbf6f676415a3e95369cfad6f5))


## v0.2.6 (2025-05-18)

### Bug Fixes

- Using headless browser ([#131](https://github.com/btech-software/agent-lab/pull/131),
  [`e3f234a`](https://github.com/btech-software/agent-lab/commit/e3f234a9bd10fd1b9afa10dda6500c7c984de0d2))

- Using xvfb wrapper for headless browser, adjusts cosign
  ([#130](https://github.com/btech-software/agent-lab/pull/130),
  [`0b97cc5`](https://github.com/btech-software/agent-lab/commit/0b97cc54e3c41df1bbff1bf436a2f9c3f206e056))


## v0.2.5 (2025-05-18)

### Bug Fixes

- Docker image auditing and python code refactoring
  ([#129](https://github.com/btech-software/agent-lab/pull/129),
  [`0d83670`](https://github.com/btech-software/agent-lab/commit/0d836706c6009244419be94f5093745ad7580c86))


## v0.2.4 (2025-05-17)

### Bug Fixes

- Adjusts chromium install command ([#128](https://github.com/btech-software/agent-lab/pull/128),
  [`ecdb178`](https://github.com/btech-software/agent-lab/commit/ecdb1781146d7b86131c02140cb6311f245f3365))

- Adjusts CI pipelines ([#128](https://github.com/btech-software/agent-lab/pull/128),
  [`ecdb178`](https://github.com/btech-software/agent-lab/commit/ecdb1781146d7b86131c02140cb6311f245f3365))

- Adjusts COPY command scope in dockerfile ([#128](https://github.com/btech-software/agent-lab/pull/128),
  [`ecdb178`](https://github.com/btech-software/agent-lab/commit/ecdb1781146d7b86131c02140cb6311f245f3365))

- Adjusts COPY command scope in dockerfile, adjusts browser-use tool call
  ([#128](https://github.com/btech-software/agent-lab/pull/128),
  [`ecdb178`](https://github.com/btech-software/agent-lab/commit/ecdb1781146d7b86131c02140cb6311f245f3365))

- Adjusts dependencies and vulnerabilities on Docker base image, upgrades browser-use
  ([#128](https://github.com/btech-software/agent-lab/pull/128),
  [`ecdb178`](https://github.com/btech-software/agent-lab/commit/ecdb1781146d7b86131c02140cb6311f245f3365))

- Adjusts dependencies versions ([#128](https://github.com/btech-software/agent-lab/pull/128),
  [`ecdb178`](https://github.com/btech-software/agent-lab/commit/ecdb1781146d7b86131c02140cb6311f245f3365))

- Rollback adjusts chromium install command
  ([#128](https://github.com/btech-software/agent-lab/pull/128),
  [`ecdb178`](https://github.com/btech-software/agent-lab/commit/ecdb1781146d7b86131c02140cb6311f245f3365))

- Upgrades libs and dockerfile ([#128](https://github.com/btech-software/agent-lab/pull/128),
  [`ecdb178`](https://github.com/btech-software/agent-lab/commit/ecdb1781146d7b86131c02140cb6311f245f3365))


## v0.2.3 (2025-05-16)

### Bug Fixes

- Adjusts coordinator and financial analyst system prompt
  ([#127](https://github.com/btech-software/agent-lab/pull/127),
  [`fda2290`](https://github.com/btech-software/agent-lab/commit/fda22904adfe1a0e4c5182bca4bc146d4832916e))

- Adjusts in system prompts to align with business requirements
  ([#127](https://github.com/btech-software/agent-lab/pull/127),
  [`fda2290`](https://github.com/btech-software/agent-lab/commit/fda22904adfe1a0e4c5182bca4bc146d4832916e))

- Adjusts planner and financial analyst system prompt
  ([#127](https://github.com/btech-software/agent-lab/pull/127),
  [`fda2290`](https://github.com/btech-software/agent-lab/commit/fda22904adfe1a0e4c5182bca4bc146d4832916e))


## v0.2.2 (2025-05-15)

### Bug Fixes

- Adjusts coordinator system prompt and CoordinatorRouter class
  ([#126](https://github.com/btech-software/agent-lab/pull/126),
  [`aba396d`](https://github.com/btech-software/agent-lab/commit/aba396dc76dacd4f5982b759b0090ffd83f86b66))


## v0.2.1 (2025-05-14)

### Bug Fixes

- Proxy timeout settings for long running operations
  ([#125](https://github.com/btech-software/agent-lab/pull/125),
  [`fb5df21`](https://github.com/btech-software/agent-lab/commit/fb5df2134f690de880150c2d733c2d82ac9c421c))


## v0.2.0 (2025-05-13)

### Features

- Dependencies updates
  ([`754769e`](https://github.com/btech-software/agent-lab/commit/754769ec7a9b0e0ad33633714a9719f2b50d202d))

- Financial struggle flow tested
  ([`754769e`](https://github.com/btech-software/agent-lab/commit/754769ec7a9b0e0ad33633714a9719f2b50d202d))

- Implements impediment checker flow with attachment support
  ([`754769e`](https://github.com/btech-software/agent-lab/commit/754769ec7a9b0e0ad33633714a9719f2b50d202d))

- Improvements in system prompts and customer complaint flow tested
  ([`754769e`](https://github.com/btech-software/agent-lab/commit/754769ec7a9b0e0ad33633714a9719f2b50d202d))

- Notebook manual execution (1)
  ([`754769e`](https://github.com/btech-software/agent-lab/commit/754769ec7a9b0e0ad33633714a9719f2b50d202d))

- Prototypes workflow (1)
  ([`754769e`](https://github.com/btech-software/agent-lab/commit/754769ec7a9b0e0ad33633714a9719f2b50d202d))

- Prototypes workflow (2)
  ([`754769e`](https://github.com/btech-software/agent-lab/commit/754769ec7a9b0e0ad33633714a9719f2b50d202d))

- Prototypes workflow (3)
  ([`754769e`](https://github.com/btech-software/agent-lab/commit/754769ec7a9b0e0ad33633714a9719f2b50d202d))

- Prototypes workflow (4)
  ([`754769e`](https://github.com/btech-software/agent-lab/commit/754769ec7a9b0e0ad33633714a9719f2b50d202d))

- Prototypes workflow (5)
  ([`754769e`](https://github.com/btech-software/agent-lab/commit/754769ec7a9b0e0ad33633714a9719f2b50d202d))

- Prototypes workflow (6)
  ([`754769e`](https://github.com/btech-software/agent-lab/commit/754769ec7a9b0e0ad33633714a9719f2b50d202d))

- Support to tools descriptions in prompt ([#124](https://github.com/btech-software/agent-lab/pull/124),
  [`59ab53e`](https://github.com/btech-software/agent-lab/commit/59ab53e62ab5e662eb25f425ce744735542eee89))


## v0.1.0 (2025-05-06)

- Initial Release
