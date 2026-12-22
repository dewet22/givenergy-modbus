# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project adheres
to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.18.0] - 2026-12-22

### ✨ Added

- per-slot charge/discharge target SOC writes on 10-slot layouts ([4753682](https://github.com/dewet22/givenergy-modbus/commit/475368278f2777c7e7841f8feb2bd06c52d98f9a))
- admit HR26 export limit to the installer tier on HYBRID_GEN3, unvalidated (#423) ([b6b7173](https://github.com/dewet22/givenergy-modbus/commit/b6b7173df5728b7565da6de829a5c599b4e2739b))
- set_enable_charge_target() / enable_charge_target() write only HR 20 ([bf28cc2](https://github.com/dewet22/givenergy-modbus/commit/bf28cc235cda46f92306583ddfb9678f845ca6b0))
- Plant.battery_pending() exposes the cold-start confirmation hold ([dd8e3f4](https://github.com/dewet22/givenergy-modbus/commit/dd8e3f43c9c284e80e2638a4057dfb05c71eb7f1))
- Plant.identity and HR(0-59) identity on EMS and Gateway models ([330bcb2](https://github.com/dewet22/givenergy-modbus/commit/330bcb2169034dabb9da2936688e95d66d9bb327))
- poll and model the EMS's IR(0-59) plant energy counters ([dc2648b](https://github.com/dewet22/givenergy-modbus/commit/dc2648b3d948761f64049df2edaa29b2c90f6a41))
- three-phase charge/discharge power rate writes (HR 1110 / 1108) ([9fd1616](https://github.com/dewet22/givenergy-modbus/commit/9fd1616a954b6986900276145d775c28658690cd))
- Gateway reads and admits its charge/discharge rate (HR 313/314) ([3bba8b8](https://github.com/dewet22/givenergy-modbus/commit/3bba8b80d22d41407161db73ef2219e51d979dbf))
- Ems.set_car_charge_boost() writes HR 2073 ([19b39d5](https://github.com/dewet22/givenergy-modbus/commit/19b39d5ddb4e2648386cba4e07e45b702bf16459))
- the Gateway uses the 10-slot map ([d044b17](https://github.com/dewet22/givenergy-modbus/commit/d044b17b48aff19a8d9ef5a740aced245c5a11e9))

### 🐛 Fixed

- zero every digit in bytes the capture redactor can't decode ([bd29c47](https://github.com/dewet22/givenergy-modbus/commit/bd29c4749841b4540320e9e53b1b4ef33396721e))
- close() always finishes cleanup and retrieves dead network task errors ([553d030](https://github.com/dewet22/givenergy-modbus/commit/553d0309d27aedf21727544c528732973a6db1eb))
- take the writer before awaiting it in close() ([85ec417](https://github.com/dewet22/givenergy-modbus/commit/85ec417b02f0b92a3b65a5d181e2aa74698c489b))
- resolve Plant.identity's source and firmware before detect() ([2859252](https://github.com/dewet22/givenergy-modbus/commit/2859252a1b9844eb77c996fbe9c542c4d86a49c6))
- refuse the EMS's relayed zero bank before detect() too ([215d016](https://github.com/dewet22/givenergy-modbus/commit/215d016e74e5adb67d7438019f70df6190e60458))
- scope the Gateway rate read and writes to GAAA0014 ([7d8289b](https://github.com/dewet22/givenergy-modbus/commit/7d8289b780b8a6490a845cb41a5414dc417534fc))
- scope the Gateway's 10-slot map to GAAA0014 ([40ef066](https://github.com/dewet22/givenergy-modbus/commit/40ef0665cb1ed25402fab2287bcdc6dfaea7e274))

### 🔒 Security

- redact LAN-config broadcasts by content; captures fail closed ([d6ea554](https://github.com/dewet22/givenergy-modbus/commit/d6ea5547c9f0a2bbaa55be23c0beed6c99b37cc3))

### 🔧 Maintenance

- cover LanConfigBroadcast.decode_main_function's non-broadcast guard ([03411c6](https://github.com/dewet22/givenergy-modbus/commit/03411c6b3194d1390b5101ab9cce98f6db17d305))
- cover close()'s queue drain and the slow-task reap path ([93310b0](https://github.com/dewet22/givenergy-modbus/commit/93310b0b400b89c9f29cc9a5f91ae6139b89ccbd))
- cover close() with a queued entry lacking frame_sent and with no tx_queue ([40feb8b](https://github.com/dewet22/givenergy-modbus/commit/40feb8b164598339edd3d05202564eb704725b81))
- say when it's safe to retry one_shot_command() writes ([95d98f6](https://github.com/dewet22/givenergy-modbus/commit/95d98f6d42ad6a5ef4168dc6a34ca1dc0a804348))
- qualify write-retry safety and route installer resets correctly ([2fb86ae](https://github.com/dewet22/givenergy-modbus/commit/2fb86ae4f8544785d29de4175a2a0863858bf0b5))
- say what battery_pending() does and doesn't tell you ([c86f508](https://github.com/dewet22/givenergy-modbus/commit/c86f508e3b3015b3af4d7a4604fab8c6eea22660))
- cover identity/resolved_model for a DTC resolve_model can't map ([5c5c373](https://github.com/dewet22/givenergy-modbus/commit/5c5c373ef7e5af2ec01190ae09f74a84a3e52ea7))

## [2.17.0] - 2026-12-22

### ✨ Added

- allow battery pause writes on HYBRID_GEN2 and poll HR300 on ARM 920 (hass#293) ([3cd1e3a](https://github.com/dewet22/givenergy-modbus/commit/3cd1e3a326fe857237926e4f9afe87ccda6a17f8))

### 🐛 Fixed

- charge slot 2 is HR 243/244 on 10-slot models ([ce7cea1](https://github.com/dewet22/givenergy-modbus/commit/ce7cea113803b0b7319688369e9c732f71450db7))

## [2.16.1] - 2026-12-22

### 🐛 Fixed

- route HYBRID_GEN3 daily battery energy to alt1 (hass#309) ([155d74d](https://github.com/dewet22/givenergy-modbus/commit/155d74d8c0c1237804bf55456f11eb4da53e1c8b))

## [2.16.0] - 2026-12-22

### ✨ Added

- allow battery pause mode/slot writes, gated by model and ARM firmware ([f545eb2](https://github.com/dewet22/givenergy-modbus/commit/f545eb28ce191545e75c5aa518c90f33df261197))
- battery pause (HR318-320) on HYBRID_GEN3 ([c233086](https://github.com/dewet22/givenergy-modbus/commit/c2330861ba2df926b0f388e1ee510cb905343cc7))

### 🔧 Maintenance

- require write evidence before widening the Gen 3 pause range ([7b41637](https://github.com/dewet22/givenergy-modbus/commit/7b416373a546b82be940bc576fe66a81419ac1bf))

## [2.15.0] - 2026-12-22

### ✨ Added

- add per-slot SOC targets for All-in-One charge/discharge slots 1-2 (hass#319) ([704c914](https://github.com/dewet22/givenergy-modbus/commit/704c9148a141e708e84268e314f93f57b7b39e83))

### 🐛 Fixed

- route three-phase inherited IR0-239 fields to native registers or None on HYBRID_3PH (hass#328) ([85a56d7](https://github.com/dewet22/givenergy-modbus/commit/85a56d79d9ee3b97e488c99d8ce62de01a93017d))

### 🔧 Maintenance

- add a tracked review bar for adversarial reviews ([9c36905](https://github.com/dewet22/givenergy-modbus/commit/9c36905639aaccf5e8424b9dcd0d967027a45ea4))
- refresh uv.lock to clear Dependabot alerts ([972d039](https://github.com/dewet22/givenergy-modbus/commit/972d039f33984efeffff6df522eae13f27db07bc))

## [2.14.0] - 2026-12-22

### ✨ Added

- Plant.number_battery_modules counts modules on any battery architecture (#434) ([c42578e](https://github.com/dewet22/givenergy-modbus/commit/c42578eb3b843709a70ec8eeb4e48130d5a1b15d))

### 🐛 Fixed

- observe exception responses the client never routes (#421) ([f7d8ff5](https://github.com/dewet22/givenergy-modbus/commit/f7d8ff5f1844017f4032b461e64e268990ac89af))
- route HYBRID_GEN1 ARM 451 battery energy to alt1 (hass#321) (#429) ([925b27a](https://github.com/dewet22/givenergy-modbus/commit/925b27aee75414251a01f3495ff1525351b66156))

### 🔧 Maintenance

- add read-only probe for battery register coverage (#417) ([9a82c19](https://github.com/dewet22/givenergy-modbus/commit/9a82c1915e655d3a39189ac8d48bedbd9c0beaae))
- pin core metadata to 2.4 so twine check passes ([0367ad7](https://github.com/dewet22/givenergy-modbus/commit/0367ad734717b27fbd193c3293f5690fa879eb02))
- remove the retired coordination inbox hooks ([043bf29](https://github.com/dewet22/givenergy-modbus/commit/043bf29f1828600a31f80714b5fcf688441be62f))
- drop the broken guard-release-commands hook ([3866be2](https://github.com/dewet22/givenergy-modbus/commit/3866be2aef3ac3a5313e9f06407c0f4ef9da1ced))
- bump pip in the uv group across 1 directory (#394) ([7d5d106](https://github.com/dewet22/givenergy-modbus/commit/7d5d10673a59ecdd2cc372fea0e5ebd660f8fcf0))
- update twine requirement from <7,>=6.0.0 to >=6.0.0,<8 (#418) ([442c221](https://github.com/dewet22/givenergy-modbus/commit/442c2218f361c028776d91a13f04c3cbcbd376d3))
- bump github/codeql-action from 4 to 4.37.4 (#419) ([3741e56](https://github.com/dewet22/givenergy-modbus/commit/3741e56d494fdf57e236465b582317d05c194ed9))
- bump pypa/gh-action-pypi-publish from 1.14.0 to 1.14.3 (#420) ([6c1f738](https://github.com/dewet22/givenergy-modbus/commit/6c1f738842b1a79ad9d8f23db01cb9e0429c015f))
- bump astral-sh/setup-uv from 8.3.2 to 10.4.2 (#425) ([a067110](https://github.com/dewet22/givenergy-modbus/commit/a0671104d2c35b69f628abd8c47b4bdd6e137999))
- bump codecov/codecov-action from 7.0.0 to 7.1.1 (#426) ([2f76b33](https://github.com/dewet22/givenergy-modbus/commit/2f76b333c13987a42efa8be90568eecb9e38f109))
- sync uv.lock with the twine <8 requirement ([ba01dcc](https://github.com/dewet22/givenergy-modbus/commit/ba01dccd75fe750197a9ea833a09c843d8692972))
- bump softprops/action-gh-release from 3.0.2 to 3.0.6 (#424) ([38bab98](https://github.com/dewet22/givenergy-modbus/commit/38bab98674f6a506558779ec422d601daafc039d))

## [2.13.0] - 2026-08-03

### 🐛 Fixed

- HYBRID_HV_GEN3 (DTC 81) is single-phase, not three-phase (hass#295) (#412) ([406639e](https://github.com/dewet22/givenergy-modbus/commit/406639e897aa01ca96aaa7cc6ee6627b8de573f3))
- suppress v_pv*/i_pv* where PV is metered AC-side (hass#281) (#414) ([8aba35a](https://github.com/dewet22/givenergy-modbus/commit/8aba35aa0817d1ddc780deffbc2a1476bf1d13bf))

### 🔧 Maintenance

- let codespell ignore verbatim doc register-name typos (#407) ([cc31e78](https://github.com/dewet22/givenergy-modbus/commit/cc31e7812fc74a5e47b10c06058b466ca299b9dd))
- add first HYBRID_GEN2 golden-master fixture (hass#293) (#408) ([e9def9e](https://github.com/dewet22/givenergy-modbus/commit/e9def9e5fb74501f54d66c79d17876c34c960141))
- correct Gen2 fixture attribution to the actual reporter (#411) ([d742896](https://github.com/dewet22/givenergy-modbus/commit/d742896f818e354e656b45f4355d50cb952fd7af))
- record the Gen2 ARM-920 counter-sample against the Smart Load gate ([fddfcf5](https://github.com/dewet22/givenergy-modbus/commit/fddfcf5495ea47c00b08a3ad9fce42f1f4cbc217))
- assert the HV Gen3 fixture's decoded-frame count and CRC cleanliness (#415) ([dbb558f](https://github.com/dewet22/givenergy-modbus/commit/dbb558f54238bda914a1f295bd6e51259a2ff89d))

## [2.12.2] - 2026-07-14

### 🐛 Fixed

- route HYBRID_GEN2 daily battery energy to alt1 (hass#293) (#406) ([5993264](https://github.com/dewet22/givenergy-modbus/commit/59932640a744225c3c3fe102d36315a23af1cd7d))

### 🔧 Maintenance

- HR111/112 is a battery C-rate (C/100), not inverter-power % ([00488ea](https://github.com/dewet22/givenergy-modbus/commit/00488ea7da255e8cfc57eeb246e7eec95ee8196e))
- correct HR111/112 C-rate provenance (current app + #302 history) ([fda01f2](https://github.com/dewet22/givenergy-modbus/commit/fda01f2d53c191d09225c330f7f9cd778335ae08))
- bump astral-sh/setup-uv from 8.2.0 to 8.3.2 (#402) ([fd9d015](https://github.com/dewet22/givenergy-modbus/commit/fd9d0155c7a76c782199d0047b553af2453f4aa5))
- bump softprops/action-gh-release from 3.0.1 to 3.0.2 (#403) ([37e1071](https://github.com/dewet22/givenergy-modbus/commit/37e10719efcc6821c64529fd3fb5c6fd2c4b5c11))
- add property-based fuzzing for framer and codec (#404) ([c460cb0](https://github.com/dewet22/givenergy-modbus/commit/c460cb0b4cfdf5466bf7efc65d908ae5eca648f0))
- add nightly deep fuzz sweep for framer/codec properties (#405) ([aa1318f](https://github.com/dewet22/givenergy-modbus/commit/aa1318f39783178f0ed34982d7ccebc5e8b940bc))

## [2.12.1] - 2026-07-12

### ✨ Added

- Plant.last_updated_at freshness signal + coalesce reader-EOF churn (#401) ([f0be0cf](https://github.com/dewet22/givenergy-modbus/commit/f0be0cf64dd0b4aa877559861216bda6781a004c))

### 🔧 Maintenance

- has_ac_config_block is a register-surface fact, not control routing ([1a4a0cb](https://github.com/dewet22/givenergy-modbus/commit/1a4a0cb5f6b5e7fcf25988046d7cca44b0e58bc0))

## [2.12.0] - 2026-07-10

### ✨ Added

- Plant.devices canonical topology walk (#106) (#396) ([d4dd722](https://github.com/dewet22/givenergy-modbus/commit/d4dd7222e02884efae6a37025af2254b1cae8e5b))
- probe_alive() — cheap reconnect liveness gate (#398) ([faa0552](https://github.com/dewet22/givenergy-modbus/commit/faa05529e52e50345d3f469d6bc16dcd3793af83))

### 🐛 Fixed

- disambiguate HV BMU serials across the full 0x50-0x6F band (#397) ([ce6da82](https://github.com/dewet22/givenergy-modbus/commit/ce6da827136cc051a8dc757a718dca676e0cc844))

### 🔧 Maintenance

- record EMS total_battery_power (IR2090) sign convention ([ba833aa](https://github.com/dewet22/givenergy-modbus/commit/ba833aade085397c8023d4f48419e5f964646c4e))

## [2.11.2] - 2026-07-10

### ✨ Added

- detect-capable 3ph HV capture + live full-cycle coverage (#370) (#393) ([a4e93bc](https://github.com/dewet22/givenergy-modbus/commit/a4e93bcbb69e799ed51514ba289db6d6b797a7a3))

### 🐛 Fixed

- widen v_battery bound to admit HV integrated-stack voltage (AIO) (#395) ([990fb46](https://github.com/dewet22/givenergy-modbus/commit/990fb46dd463d51ee702300032e1d0281dc68277))

## [2.11.1] - 2026-07-10

### ✨ Added

- MockPlant.from_spec — declarative synthetic register state (#324) (#391) ([f19ceac](https://github.com/dewet22/givenergy-modbus/commit/f19ceaca8acc83b5608e7c752f712d06ac98c345))

### 🐛 Fixed

- fail-closed envelope-serial redaction in FrameRedactor + NUL-tolerant scanner pattern (#392) ([768f531](https://github.com/dewet22/givenergy-modbus/commit/768f5317c43083dd404a5c06f5f17904471542e4))

### 🔧 Maintenance

- structured issue forms for device validation + capture/probe intake (#390) ([106c3d5](https://github.com/dewet22/givenergy-modbus/commit/106c3d5f02966177029a61ba44b39b1c57933378))

## [2.11.0] - 2026-07-09

### ✨ Added

- add remaining battery energy fields (#386) ([ab29ea5](https://github.com/dewet22/givenergy-modbus/commit/ab29ea5e9042a224c9cc14171421cd685d1a69ab))
- return all-None placeholders for known-but-unreachable battery/meter addresses (#213) (#389) ([0e7afc8](https://github.com/dewet22/givenergy-modbus/commit/0e7afc8ca47e316c12b60af8c45a165fa39a82bb))

### 🐛 Fixed

- rename mislabelled cluster count registers IR67/IR68 (#382) (#384) ([7f81e2a](https://github.com/dewet22/givenergy-modbus/commit/7f81e2a16491cf38a7d7c7a1e6f2cc14e75e46e4))
- correct 12 installer-config register scales + add v4.1.6 reconciliation sweep (#387) ([6547434](https://github.com/dewet22/givenergy-modbus/commit/65474341457d483e4c178786ed909e18ff55e74f))
- redact leaked BCU serial in old 3ph capture + add serial-scan script (#388) ([7f6c160](https://github.com/dewet22/givenergy-modbus/commit/7f6c1605fd0aa0536fdcabbeec83052a8d6d23f1))

## [2.10.3] - 2026-07-09

### 🐛 Fixed

- decode all temperature registers as signed two's-complement (#381) ([330073e](https://github.com/dewet22/givenergy-modbus/commit/330073ea6d81746d8d4ee2287caa2387f4499cd1))

## [2.10.2] - 2026-07-09

### ✨ Added

- land multi-module 3ph HV capture + BCU unit serial (#265, #375) (#377) ([edfcbfe](https://github.com/dewet22/givenergy-modbus/commit/edfcbfe96bb7ec8af0c2d669bbd424cd1423b63c))
- detect-inclusive AIO direct capture — first clean live full-cycle (#380) ([f8b9ddb](https://github.com/dewet22/givenergy-modbus/commit/f8b9ddbd95fa2c515a7b40aa732ee89eaea712a8))

### 🐛 Fixed

- redact HV BMU per-module serials in captures (#375) (#376) ([2a72a45](https://github.com/dewet22/givenergy-modbus/commit/2a72a45c8d2d3d778a1135dae66d5a5903030250))

## [2.10.1] - 2026-07-08

### 🔄 Changed

- Live full-cycle integration test: MockPlant → detect/load_config/refresh → full Plant decode (#371) ([ecce62a](https://github.com/dewet22/givenergy-modbus/commit/ecce62af85f10f6a0919b7a8ca195ec21393b00e))

### 🐛 Fixed

- report AIO power in house convention (positive = discharge) (#372) ([52abfee](https://github.com/dewet22/givenergy-modbus/commit/52abfee17493bfe439d0a5522db5d630878b539c))

## [2.10.0] - 2026-07-08

### 🔄 Changed

- Manifest Slice A: register-semantics routing + per-model renames (#293) (#365) ([78f82ac](https://github.com/dewet22/givenergy-modbus/commit/78f82ac00484d325ef1e5e69d6acd4479e40e475))
- Manifest Slice B: fact-table consolidation (#293) (#366) ([a30029e](https://github.com/dewet22/givenergy-modbus/commit/a30029e337e88d4e33e07e81ff3182fe90467147))
- Manifest Slice C1: polling-range manifest (#293) (#367) ([1d5e167](https://github.com/dewet22/givenergy-modbus/commit/1d5e1677f8cb14c8bfd5f9804b2d2b2692756f33))
- Manifest Slice D: write surface (#293) (#369) ([c5bd01e](https://github.com/dewet22/givenergy-modbus/commit/c5bd01efa90dffa29960fbafdd12df30d3855ecc))

### 🔧 Maintenance

- share the BCU-count/module-count register decode (#293) (#368) ([ca58f5a](https://github.com/dewet22/givenergy-modbus/commit/ca58f5a3a71ae1f778584eb9843400f6a4d84392))

## [2.9.8] - 2026-07-07

### 🐛 Fixed

- coalesce identical splice-reject WARNINGs during sustained bursts (#355) (#364) ([426e233](https://github.com/dewet22/givenergy-modbus/commit/426e23324d8ed1bf31afb9816ffd55a6aeee6274))

## [2.9.7] - 2026-07-07

### 🐛 Fixed

- default select_gateway to the V1 word order; commit first Gateway fixtures (#360) (#361) ([4d2fd62](https://github.com/dewet22/givenergy-modbus/commit/4d2fd62192d259aa74cb9f1f083e9795f9e30a46))

### 🔧 Maintenance

- add evidence-based supported-hardware matrix to the README (#363) ([91b53a0](https://github.com/dewet22/givenergy-modbus/commit/91b53a0d275227a7443fe2c05a4c805599675a39))

## [2.9.6] - 2026-07-02

### 🐛 Fixed

- tolerate silence at 0x32 in the detect LV preamble (#358) (#359) ([65686ac](https://github.com/dewet22/givenergy-modbus/commit/65686ac718775757bed997361088d537fa8b6276))

## [2.9.5] - 2026-07-02

### 🐛 Fixed

- downgrade peer-initiated disconnect logs from CRITICAL to WARNING ([92c9112](https://github.com/dewet22/givenergy-modbus/commit/92c91120ecbd1511a9d817867b4f9cde7d8d325f))
- graceful connection teardown + typed ConnectionLost on unexpected drops (#356) (#357) ([de2b778](https://github.com/dewet22/givenergy-modbus/commit/de2b77893b623c68ebb6a901999e55e0d2a372f1))

## [2.9.4] - 2026-06-30

### 🐛 Fixed

- route caps-absent 0x32 reads to the battery guard (#352) (#354) ([a923197](https://github.com/dewet22/givenergy-modbus/commit/a92319739b50c133f7c128738d40f36c27bc0cf6))

### 🔧 Maintenance

- address inverter-bank tests at 0x11, not 0x32 (#352 prep) (#353) ([9b32b84](https://github.com/dewet22/givenergy-modbus/commit/9b32b840c04b3f87f6caf44ad7c6548958b303a5))

## [2.9.3] - 2026-06-30

### 🐛 Fixed

- refuse internally-impossible battery baselines and heal poisoned caches (#350) (#351) ([27aff26](https://github.com/dewet22/givenergy-modbus/commit/27aff2681cb7c734ff648ae719b29f1c72b81d2c))

### 🔧 Maintenance

- diagram detect()'s strategise/probe/derive loop (#268) (#348) ([c1893a9](https://github.com/dewet22/givenergy-modbus/commit/c1893a93b73281a4c1b2b413f26b66e54f581882))
- diagram the refresh() decomposition (#268) (#349) ([81cb29b](https://github.com/dewet22/givenergy-modbus/commit/81cb29bfa88e2ab9c56eac4752c9a9701c1ecbe3))

## [2.9.2] - 2026-06-29

### ✨ Added

- skip detect-confirmed-absent banks in refresh() (#268 slice 5) (#347) ([282a95e](https://github.com/dewet22/givenergy-modbus/commit/282a95efa38427c99abeb9cc4afc79cd7e9c5dba))

## [2.9.1] - 2026-06-29

### ✨ Added

- generalise refresh skip-if-fresh to all banks via max_age (#268 slice 4) (#346) ([69a4feb](https://github.com/dewet22/givenergy-modbus/commit/69a4febca979629104bf551d1a6eb4bf8f228374))

## [2.9.0] - 2026-06-29

### ✨ Added

- Plant.from_caches() — derive a fully-typed plant from a register dump, no live client (#268) (#343) ([098f1bf](https://github.com/dewet22/givenergy-modbus/commit/098f1bf5e8e3504d15a24cf348e49978224bdbd1))
- tri-state register-block presence marker (#268 slice 1) (#344) ([d0324c8](https://github.com/dewet22/givenergy-modbus/commit/d0324c8eca1aaf081800ebc69555ceb1f3806b41))
- extract detect() into strategise/probe/validate loop (#268 slice 2) (#345) ([eedec43](https://github.com/dewet22/givenergy-modbus/commit/eedec43d15094eee2300c9509a1b8d52eafbaf59))

## [2.8.0] - 2026-06-29

### ✨ Added

- extend _DTC_RATED_POWER from the app v4.0.7 model-code table (#320) (#340) ([bd4416b](https://github.com/dewet22/givenergy-modbus/commit/bd4416bec76fe6858faadfc3d8989e7710894196))

### 🐛 Fixed

- split single-phase fault_code into inverter_fault_code + inverter_warning_code (#330) (#335) ([ab3e11e](https://github.com/dewet22/givenergy-modbus/commit/ab3e11ee7a5b823fbaa32a25ea547c25e1b4fd65))
- mock-server fails loud on a capture that parses to zero frames (#322) (#336) ([fdf234c](https://github.com/dewet22/givenergy-modbus/commit/fdf234c3cf36a66e56df03b028d6230c6644d8ad))
- HR1063 is an export-rate %, not a power — rename + correct bound + add setter (#263) (#337) ([b74fe0c](https://github.com/dewet22/givenergy-modbus/commit/b74fe0c636209fe402e9fe0b91752e8151f36063))
- gate HR311/317 (export priority, EPS enable) on has_ac_config_block (#297) (#338) ([a2058b1](https://github.com/dewet22/givenergy-modbus/commit/a2058b14dbb660fc329a35cbf82d9c50502690c1))
- decode 3ph per-phase active power as signed watts; rename off p_load_ac*/p_out_ac* (#185) (#341) ([40425e3](https://github.com/dewet22/givenergy-modbus/commit/40425e36d02226a9422471ee16e0da786b17c4f8))
- scale e_inverter_export_total as 0.1 kWh (#182) (#339) ([7df4f9d](https://github.com/dewet22/givenergy-modbus/commit/7df4f9daab90155ec4ae040f92b2bd2fc313e406))

## [2.7.1] - 2026-06-29

### 🐛 Fixed

- re-enumerate a cold-start-held LV battery in detect() (hass#233) (#334) ([6fcb906](https://github.com/dewet22/givenergy-modbus/commit/6fcb906f48b9eab7dd469da5950155a550734c47))

## [2.7.0] - 2026-06-28

### ✨ Added

- decode HV BMU per-cell data from per-module device addresses (#265) (#326) ([8299845](https://github.com/dewet22/givenergy-modbus/commit/829984556aca7b62b6d6e406c4d09b084376b959))
- rename HR63-83 grid-protection fields (_1/_2/_3 → _trip/_reconnect/_grid) + installer-tier setters (#327) ([b5b98f5](https://github.com/dewet22/givenergy-modbus/commit/b5b98f521981e391274037288d172d41c01b37ad))
- validate fault tables against installer enums + decode BMS/HV diagnostics (#328) ([8a0b40b](https://github.com/dewet22/givenergy-modbus/commit/8a0b40b754ae6cc0706a6682ff08466125b02bba))
- decode HR84–156 protection/adjustment/grid-compliance zones + device-address map (#331) ([8c8c6b0](https://github.com/dewet22/givenergy-modbus/commit/8c8c6b0edfb333f0d3ab1377cdd31f56bf7b5438))

### 🔧 Maintenance

- GivEnergy installer-app register reference (+ consistent oblique provenance) (#325) ([eba5c45](https://github.com/dewet22/givenergy-modbus/commit/eba5c45f63a532e6e437bf8d435e3bfa1f617bf9))
- mark HV BMU per-cell decode wire-confirmed (#265) (#333) ([f6e6edc](https://github.com/dewet22/givenergy-modbus/commit/f6e6edcdf6abf0c6b840532fbb64225f60f75173))

## [2.6.1] - 2026-06-27

### ✨ Added

- decode the installer-config register block for read-back (#321) ([ef23a1b](https://github.com/dewet22/givenergy-modbus/commit/ef23a1bf093c7340871852a148f14a7cf69ec731))

### 🔧 Maintenance

- enrich 2.6.0 changelog with register provenance and installer-tier rationale ([cec5807](https://github.com/dewet22/givenergy-modbus/commit/cec5807302c0cfba323205d5b3177c92f3698a81))
- writable registers reference (#317) ([943d6f3](https://github.com/dewet22/givenergy-modbus/commit/943d6f3853e18881c47cea84cd2079efaa7c31a6))
- correct HR300-359 block comment to reflect has_ac_config_block gating (#319) ([d0c40fe](https://github.com/dewet22/givenergy-modbus/commit/d0c40fed8a778cfa4a8d561e243efdb8902dab44))

## [2.6.0] - 2026-06-26

### ✨ Added

- **Installer-tier write surface** (`INSTALLER_WRITE_REGISTERS` + `installer_command()`) (#315) ([06e1bf0](https://github.com/dewet22/givenergy-modbus/commit/06e1bf02f3c92288077e73e46aa391747070ebb6))

  A dedicated write path for grid-safety and factory registers that the GivEnergy
  app gates behind an installer login. These are kept strictly separate from the
  normal `one_shot_command()` path — both at the PDU validation layer and at the
  client layer — so installer registers can never be written accidentally via the
  standard API. The tier covers grid protection limits, EV charger config,
  generator settings, smart-load controls, and battery nominal parameters.
  Destructive operations (factory reset, black-start, energy-total reset) are
  admitted but require an explicit `confirm=True` argument. The motivation: with
  GivEnergy in administration, there is no longer a field engineer path to correct
  factory misconfiguration — this is now the only viable route for affected users.

- **Decode gap registers** (#316) ([780cd54](https://github.com/dewet22/givenergy-modbus/commit/780cd540fd53e5130c37ff0d22b2da72815a2405))

  Adds `Def` entries for holding registers that were already in live poll ranges
  but had no decode — extending the model without any new polling overhead:

  - **HR(63–83)** — AC grid protection: three-level voltage/frequency trip limits
    and trip-time windows (`v_ac_low/high_limit_N`, `f_ac_low/high_limit_N`,
    `t_ac_low/high_voltage/freq_N`, `v_ac_10min_protect`). Converters inferred
    from the three-phase parallel block (HR1018–1042); unverified on live
    single-phase hardware — marked for revision if a future capture disagrees.
  - **HR(308–310)** — battery topology: rated power (W), rated current (A), and
    max charge percentage. Register addresses extracted from the GE app 4.0.7
    binary; scale unconfirmed on live hardware.
  - **HR(1000), HR(1005), HR(1048), HR(1077)** (three-phase) — `system_enable`,
    `real_time_control`, `q_lock_out_power`, `pv_input_mode`; gaps in the
    existing 1000–1124 three-phase block.

  Two unpollable blocks are pre-staged with Defs and gated-off capability flags
  (defaulting to no-poll for every current model, following the smart-load
  precedent):

  - **HR(499–510)** — HV cabinet topology (`has_hv_cabinet_block`)
  - **HR(20000–20051)** — peak-shaving configuration (`has_peak_shaving_block`)

  These will become live once a confirming capture arrives and a model is added
  to the capability set.

### 🔧 Maintenance

- Add GivEnergy app 4.0.7 register inventory and audit reconciliation baseline (#314) ([fa12d33](https://github.com/dewet22/givenergy-modbus/commit/fa12d3385290ec2ed402cb2bc3ea85c6f37aba07))

  Reconciliation now runs as a regression test in CI; matched count improved from
  292 → 340 as gap registers were decoded in #316.

## [2.5.13] - 2026-06-26

### ✨ Added

- add e_pv_direct_today computed field (#313) ([d31a0d1](https://github.com/dewet22/givenergy-modbus/commit/d31a0d1406ca6a4bd544adc80fc086b12b601cf3))

## [2.5.12] - 2026-06-25

### ✨ Added

- add e_self_consumption_today/total computed fields (#312) ([a286989](https://github.com/dewet22/givenergy-modbus/commit/a286989878217d8f3e534fec8dc3c596fe441f23))

## [2.5.11] - 2026-06-25

### ✨ Added

- opt-in heal-adopt for sustained legitimate >=2-physics step (#299) (#310) ([5a84b65](https://github.com/dewet22/givenergy-modbus/commit/5a84b65c3f9afb63657c43c089b161c079e11de5))

## [2.5.10] - 2026-06-25

### 🐛 Fixed

- gate temp-zero cohort on stale-bypass and short-read adopt paths (#294) ([f6f61af](https://github.com/dewet22/givenergy-modbus/commit/f6f61affbb71481b62f7bcceb425429548f7fa56))

### 🔧 Maintenance

- lock in IR(1061-1099) grid-block decode from the lamztib capture (#141) (#309) ([85dd4d6](https://github.com/dewet22/givenergy-modbus/commit/85dd4d6037c53d8c9632b3b898f5e6b1c0c18d8a))

## [2.5.9] - 2026-06-25

### 🐛 Fixed

- restore the 1-floor on AC battery-limit setters (HR313/314) (#306) ([640304d](https://github.com/dewet22/givenergy-modbus/commit/640304df6c42867faa430e354ae6629fdda07b4d))
- correct ExportPriority HR311 mapping (#303); note HR50 EMS no-op (#304) (#307) ([f777dba](https://github.com/dewet22/givenergy-modbus/commit/f777dba13baada8a36fd56670a8ec283ba1b3382))

### 🔧 Maintenance

- soften ExportPriority mapping claim (#303) (#305) ([c52c07d](https://github.com/dewet22/givenergy-modbus/commit/c52c07d4017611fd374e73679900ebb7c4c1e740))

## [2.5.8] - 2026-06-24

### ✨ Added

- widen battery power-limit bounds to 0-100% (HR111/112, HR313/314) (#301) ([64dbd40](https://github.com/dewet22/givenergy-modbus/commit/64dbd406d5d8dea6ca33b1b47b63f088b595adec))

### 🔧 Maintenance

- drop automated downstream notify in favour of coordinator messaging ([21c3d24](https://github.com/dewet22/givenergy-modbus/commit/21c3d2433386d25336bd1c033adfba57365091e1))

## [2.5.7] - 2026-06-24

### 🐛 Fixed

- widen cell_mV/v_out thresholds for the near-full-SOC knee (#299) (#300) ([67096d3](https://github.com/dewet22/givenergy-modbus/commit/67096d361bcac445b510c5f3d1bfbd0f11915a16))

## [2.5.6] - 2026-06-24

### ✨ Added

- enable battery_*_limit_ac (HR313/314) writes for single-phase AC (#295) (#296) ([3496d19](https://github.com/dewet22/givenergy-modbus/commit/3496d194698dae3e22d1f1b89c8b04c5f4dca8c8))

### 🐛 Fixed

- disambiguate serials in main() + deprecate `python -m` serve path (#292) ([649207c](https://github.com/dewet22/givenergy-modbus/commit/649207cf0dd80ae615778cade5cf6114852c2366))

## [2.5.5] - 2026-06-23

### ✨ Added

- confirm cold-start battery baseline before adopting (#289) (#291) ([595a937](https://github.com/dewet22/givenergy-modbus/commit/595a9378d46e68eb740f164660c1f8aec023bb23))

### 🐛 Fixed

- disambiguate EMS managed-inverter slot serials by slot index (#290) ([cc247c4](https://github.com/dewet22/givenergy-modbus/commit/cc247c49994a2c566054d489cf3257c7badf2bdb))

### 🔧 Maintenance

- bump cryptography in the uv group across 1 directory (#260) ([50e021c](https://github.com/dewet22/givenergy-modbus/commit/50e021c9465c554e006107a00809d931a0b5f949))
- bump softprops/action-gh-release from 3.0.0 to 3.0.1 (#277) ([b7ae7d7](https://github.com/dewet22/givenergy-modbus/commit/b7ae7d76f01fdf8b443bba76c83989025093b7d1))
- bump actions/checkout from 6 to 7 (#278) ([41094b2](https://github.com/dewet22/givenergy-modbus/commit/41094b29ee9d9a929c1114b785482f52508c4667))

## [2.5.4] - 2026-06-23

### 🐛 Fixed

- hold scalar-immutable battery disagreements, heal only after long (tunable) insistence (#287) ([a4336e0](https://github.com/dewet22/givenergy-modbus/commit/a4336e07baaf695ccd9cfaa724ade1257299fb19))

## [2.5.3] - 2026-06-23

### ✨ Added

- per-device comms-quality counters on Plant (CRC, splice, retries) (#285) ([7fd07c1](https://github.com/dewet22/givenergy-modbus/commit/7fd07c1ec48be2cc16b322f055987935c202a49b))

### 🐛 Fixed

- give multi-instance devices distinct serials to avoid collisions (#283) ([6ec8692](https://github.com/dewet22/givenergy-modbus/commit/6ec86929b60ab99ba0c2c715998031733cdc1e5f))

## [2.5.2] - 2026-06-23

### 🐛 Fixed

- recover a poisoned scalar-immutable battery baseline (#281) (#282) ([5c2ff95](https://github.com/dewet22/givenergy-modbus/commit/5c2ff955fbf1a4412f65b7a15c583f4284e07196))

### 🔧 Maintenance

- cover write-register guards, heartbeat round-trip, command wrappers (#280) ([0960488](https://github.com/dewet22/givenergy-modbus/commit/09604883c291de3e087526d7aceadc3e3520f247))

## [2.5.1] - 2026-06-22

### 🐛 Fixed

- de-noise #256 splice-guard singleton path (thresholds + logging) ([e116b65](https://github.com/dewet22/givenergy-modbus/commit/e116b6571c989691edb10f3aaa75eae548f78774))

## [2.5.0] - 2026-06-17

### ✨ Added

- model-aware write rejection + dry_run in one_shot_command (Pillar A) ([485c95d](https://github.com/dewet22/givenergy-modbus/commit/485c95d409aa09bd5624f1f7891584647eafce75))
- AioBatteryModule.REGISTER_GETTER for staleness gating (#273) ([fb24d79](https://github.com/dewet22/givenergy-modbus/commit/fb24d79e51ba56f135a825c228e72c9427c93b72))

### 🐛 Fixed

- tear down connection when detect() fails (atomic connect+detect, #274) ([ed2985a](https://github.com/dewet22/givenergy-modbus/commit/ed2985a5a2efac7eec8acc67176d035fc09bb795))

## [2.4.0] - 2026-06-17

### ✨ Added

- add compact probe-dump serialisation (to_compact/parse_compact) ([4ec5f1e](https://github.com/dewet22/givenergy-modbus/commit/4ec5f1e3cf21ef777b94db2009fda7abfca0d345))

### 🔧 Maintenance

- add first real three-phase capture fixture + wire-level regression test ([4c7e55e](https://github.com/dewet22/givenergy-modbus/commit/4c7e55e69198dec42cceacc9f595546083024d0f))

## [2.3.3] - 2026-06-17

### ✨ Added

- derive three-phase p_battery and e_battery_throughput (#262) ([52737cf](https://github.com/dewet22/givenergy-modbus/commit/52737cf05a16ace1a5376410eafe7b402c3d2b66))
- add set_charge_target_soc + clarify set_charge_target naming (#243) ([1cb20c5](https://github.com/dewet22/givenergy-modbus/commit/1cb20c5a42944540930060aeffbf95ed9e85b9e7))

### 🐛 Fixed

- correct three-phase i_battery scale (deci → centi) (#264) ([fd64bb9](https://github.com/dewet22/givenergy-modbus/commit/fd64bb99e91ea973bb04efca759f0ce4fe294150))

### 🔧 Maintenance

- allowlist read-only dev commands in project settings ([1d4564d](https://github.com/dewet22/givenergy-modbus/commit/1d4564d6e790612bd4d78dad8205db1054accad5))
- bump astral-sh/setup-uv from 7.6.0 to 8.2.0 (#259) ([2c9b0dd](https://github.com/dewet22/givenergy-modbus/commit/2c9b0dd99d350fd63569d722c327761ceca94c36))

## [2.3.2] - 2026-06-14

### 🐛 Fixed

- guard LV battery banks against sub-bus splice corruption (#256) (#258) ([44d6444](https://github.com/dewet22/givenergy-modbus/commit/44d64446705dc981368e4b392d355556ef2cc0e0))

### 🔧 Maintenance

- add battery sub-bus splice corpus tools (#147, #256) (#257) ([29b6889](https://github.com/dewet22/givenergy-modbus/commit/29b68895797da184da6a9c79d7a24c815f048603))

## [2.3.1] - 2026-06-12

### ✨ Added

- map IR(105-107) — LV energy totals + force-discharge flag (#251) ([4150f11](https://github.com/dewet22/givenergy-modbus/commit/4150f11c140b57367c2ccb8208e77470faba8cc4))
- map LV BCU block at 0x31 IR(60-63) (#241) (#253) ([e9cf91b](https://github.com/dewet22/givenergy-modbus/commit/e9cf91bd593fd9314cd3a2231b331b50450e67c8))
- non-negative directional power sensors (#205) (#254) ([7cef175](https://github.com/dewet22/givenergy-modbus/commit/7cef17578944730ddf436d780795990b32700b45))

### 🐛 Fixed

- pf formula + ChargeStatus enum (#209, #222) (#252) ([7245382](https://github.com/dewet22/givenergy-modbus/commit/7245382fddb75d104a99c848736bb93d7b0ed7fa))
- CRC-failed frames must not commit over good cache (#255) ([6edbc38](https://github.com/dewet22/givenergy-modbus/commit/6edbc38745f0899b2cdcb4d54c4a3dd3c34a0839))

## [2.3.0] - 2026-06-11

2.3.0 is a register-correctness and addressing release, shaped by field
evidence rather than the roadmap's planned theme — the write-safety pillar
moves to 2.4.x. Two behaviour changes lead it, both capture-proven.

### Highlights

- **Inverter addressing unified on `0x11`** (#189): the `0x31` read-alias for
  AC and HYBRID_GEN1 is retired. Live validation on both families showed
  `0x11` serves the full register file — the old "identity-only" claim was an
  artefact of passive dongle captures — and it is where the official app
  reads and writes. Capabilities persisted with the old `0x31` keep working
  (the hardware facade still answers there) and self-heal to `0x11` on the
  next `detect()`; no consumer action needed.
- **Meter power-factor decode fixed** (#246): `pf_*` (IR 80–83) was decoded
  as unsigned milli, producing impossible values like 9.998; the correct
  encoding is signed int16 ×1e-4 in the EE [−1, +1] convention. Apparent
  power gains its deci scaling (0.1 VA, unsigned), and reactive power is
  confirmed correct at 1 var — all three scales settled against capture
  evidence via the displacement-PF identity, and pinned by a golden-master
  test so they can't silently regress.
- **Migration guide for fork consumers**
  ([migrating-from-the-async-fork](https://dewet22.github.io/givenergy-modbus/migrating-from-the-async-fork/), #244):
  the import map, polling-lifecycle change, command mapping and attribute
  rename table for moving from the community `givenergy_modbus_async` fork to
  this library — written for GivTCP's port, useful to any fork descendant.
- **Per-register provenance accessors** (#248): public access to a field's
  backing registers and their per-register freshness — early groundwork for
  the provenance pillar.
- **`i_battery`** — signed per-pack battery current (IR 95, #239) — plus an
  audit extension that diffs device sections against their getters, closing
  the blind spot that had hidden it (#240).
- **Redaction hardening** (#245): identifier registers are auto-discovered
  across all model modules, so a future device type can't silently miss
  share-safe redaction coverage.

### ✨ Added

- map IR(95) Im_Avg as i_battery — signed per-pack current (#239) ([cc494d1](https://github.com/dewet22/givenergy-modbus/commit/cc494d1c829307b3426119e4a9e735e0cdf8eb83))
- diff device sections against their getters — close the IR95 blind spot (#240) ([d8dd183](https://github.com/dewet22/givenergy-modbus/commit/d8dd183233d102e8d2986449715d64b394b74fe5))
- auto-discover identifier registers for redaction across all model modules (#245) ([61a0a09](https://github.com/dewet22/givenergy-modbus/commit/61a0a09dc64f466a11f0f6593b3653848cfc8781))
- public accessors for a field's backing registers + per-register freshness (#248) ([106f4be](https://github.com/dewet22/givenergy-modbus/commit/106f4beca08bed86af03553f1d152b2f5d0e8313))
- retire 0x31 read-alias — inverter addressing unified on 0x11 (#249) ([5bada9a](https://github.com/dewet22/givenergy-modbus/commit/5bada9a60341c786270513ff3141eb31ad03e5ea))

### 🐛 Fixed

- pf_* decode as signed int16 ×1e-4; p_apparent_* deci-scaled (#250) ([b02b57a](https://github.com/dewet22/givenergy-modbus/commit/b02b57a8897e627e50e77b53584c4bd67f201aaf))

### 🔧 Maintenance

- add migration guide for givenergy_modbus_async fork consumers (#244) ([a4c970d](https://github.com/dewet22/givenergy-modbus/commit/a4c970dd1495b2227bf39daa107ab503cebc2518))
- release notes + roadmap sequencing for 2.3.0 ([2b6b622](https://github.com/dewet22/givenergy-modbus/commit/2b6b62290cd1989ebdc7d9823d6bf9032f534927))

## [2.2.0] - 2026-06-10

2.2 reshapes how a system is modelled and hardens the library end to end. The
headline is the graph-shaped Plant (#106): instead of a flat model interrogated
through scattered `is_*`/`has_*` predicates, a Plant now enumerates its hardware
as typed devices — inverter, batteries, EMS, gateway, AIO battery modules — each
addressable in its own right. The same release line absorbed a full security
audit and a series of device-identity fixes, so serial numbers are now reliable
across the whole detect→refresh lifecycle.

### Highlights

- **Typed-device enumeration — `Plant.devices`** (#106): walk a system's hardware
  as typed devices rather than reading raw register caches or model predicates.
- **Reliable device identity**: serial reconciliation via `Plant.serial_index`
  (#106), a single authoritative `Plant.inverter_serial` accessor that stays
  correct from first detect through every refresh (#227), and a fix for
  peripheral responses clobbering the inverter serial (givenergy-hass#95).
- **Per-module AIO battery data** exposed as enumerable devices (#192).
- **Share-safe diagnostics**: `RegisterCache.redact_serials()` and `Plant.redact()`
  produce exports with serial numbers redacted, for attaching to issues (#212).
- **Model-aware write commands** for three-phase inverters and EMS plants
  (#75, #203): model-specific command mixins route writes to the correct
  registers for the hardware, with write safety enforced by the global
  allowlist at the PDU layer. Per-model allowlists are laid out as groundwork
  but not yet enforced.
- **Frozen-BMS detection** via a content-staleness primitive, so consumers can
  tell live data from a stuck cache (#91).

### Security

This release carries the library's share of a coordinated security audit that
swept all three GivEnergy repositories — the modbus library, the Home Assistant
integration, and the CLI — conducted end-to-end by Anthropic's Mythos/Fable
model, with every finding either fixed or closed with documented analysis
(#223, #224). On the library side it delivered: a published `SECURITY.md` and
threat model, fail-closed serial redaction, write-path input validation (bools
and non-integral values are rejected before they reach a register), hardening
of the decode layer against malformed frames and tampered cache files, an
opt-in strict CRC mode (`ReadRegistersResponse.strict_crc`), and a hardened CI
supply chain (actions pinned to commit SHAs, least-privilege workflow
permissions).

### Breaking changes & migration from 2.1

- `first_battery_serial_number` has been removed (#191) — it was unreliable on
  real hardware. Use the typed-device enumeration or `Plant.serial_index`.
- For inverter identity, prefer the new `Plant.inverter_serial`;
  `Plant.inverter_serial_number` remains but is now a fallback surface and a
  candidate for deprecation in a future release.
- Topology checks built on flat predicates or raw register caches keep working,
  but the typed-device API is the supported path going forward — new device
  types will appear there first.

### Home Assistant

The Home Assistant integration
([givenergy-hass](https://github.com/dewet22/givenergy-hass)) ships its 1.2.0
line on 2.2, and it is the most visible beneficiary of the typed device model.
All-in-One systems now surface each removable battery module as its own HA
device — parented to the inverter, identified by the module's serial, with its
24 per-cell voltages and temperatures as diagnostic sensors — so the
cell-balance heatmap and pack-health views work at module granularity,
validated end-to-end on a real four-module unit. The 2.2 identity fixes also
resolve a long-standing All-in-One collision where the inverter device could
merge into one of its own battery modules.

Beyond the device model, 1.2.0 adds always-positive Grid Power Import/Export
sensors that suit the Energy Dashboard's two-sensor grid option directly,
hardens debug-capture access behind admin tokens and single-capture signed
links (following a security review of the integration that found no
exploitable vulnerabilities), and inherits the library's rejection of the
dongle's transient all-zero register blocks — last-good values are kept rather
than zeros reaching your sensors. There's no migration on upgrade; AIO owners
who ran an early 1.2.0 pre-release should remove and re-add the integration
once to clear stale entities.

### givenergy-cli

The CLI ([givenergy-cli](https://github.com/dewet22/givenergy-cli)) tracks 2.2
in its 1.5 line: the TUI gains Glance/Flow/Analyst views mirroring the Home
Assistant dashboards, warm starts become near-instant by caching the detected
topology, and a new Controls view sends inverter writes — the CLI's first step
beyond read-only, gated behind an explicit `--allow-writes` flag. Diagnostic
exports are share-safe by default, with serial numbers redacted. Nothing
changes for users beyond a normal upgrade — the graph-shaped Plant and the
register renames were absorbed inside the CLI.

### ✨ Added

- hand-authored release-notes file leads the generated section (#236) ([cba2c59](https://github.com/dewet22/givenergy-modbus/commit/cba2c59ccde6337843be1bb08107ae38cc495c24))

### 🔧 Maintenance

- backfill the 2.1.6 section onto v2.2 (#237) ([f04d436](https://github.com/dewet22/givenergy-modbus/commit/f04d4362daf5600cbdc8bd3bbe0fbe824e2fd0f1))

## [2.2.0rc6] - 2026-06-10

### ✨ Added

- add unified inverter_serial accessor (#227) (#234) ([5e7bbb0](https://github.com/dewet22/givenergy-modbus/commit/5e7bbb098e122d33cf67136b1956717d3d899c8b))

### 🐛 Fixed

- close redact_serials() gaps — meter serial + Plant header (#224 H2) ([2433494](https://github.com/dewet22/givenergy-modbus/commit/2433494604ced97de212d0f2a43ae623ddd95c2d))
- security-audit batch 3 — write-path assurance (#224) ([9dbdf00](https://github.com/dewet22/givenergy-modbus/commit/9dbdf002a524edf28bef7ce6b135c910e8cfd155))
- security-audit batch 4 — adversarial-input & decode-boundary hardening (#224) (#230) ([8dc4903](https://github.com/dewet22/givenergy-modbus/commit/8dc490302efc8baba0106cf0fde6767b9c4df20c))

### 🔧 Maintenance

- confirm IR(42) p_load_demand includes the EPS branch (IR31) (#231) ([fd2f08c](https://github.com/dewet22/givenergy-modbus/commit/fd2f08cc9dd14d0a8b24c4bc41f7fca8523f1228))
- shared power-flow state classification spec (draft for cli/hass sign-off) (#232) ([848d706](https://github.com/dewet22/givenergy-modbus/commit/848d70618721194bffbb2927aac9690df37c1a0d))
- security-audit batch 5 — supply-chain hardening + inbox de-advertise (#224) (#233) ([d74d3df](https://github.com/dewet22/givenergy-modbus/commit/d74d3df2a351acd1edd400c877a668136777ec25))

## [2.2.0rc5] - 2026-06-10

### 🐛 Fixed

- inverter serial overwritten by peripheral responses (hass#95) ([24da545](https://github.com/dewet22/givenergy-modbus/commit/24da54553ec55105e88b9b18aa0853573a456b2e))

## [2.2.0rc4] - 2026-06-10

### 🐛 Fixed

- security-audit batch 1 quick wins (#224) ([07b6b67](https://github.com/dewet22/givenergy-modbus/commit/07b6b67a636657a87d744333aad19a7c970b8979))

### 🔧 Maintenance

- post-v2.2 unified roadmap (#221) ([d2d7a98](https://github.com/dewet22/givenergy-modbus/commit/d2d7a98a6fc192eeb19391e27d5bb34caa3b0cda))
- security policy + committed audit, 2026-06-10 (#223) ([4ef9d66](https://github.com/dewet22/givenergy-modbus/commit/4ef9d66f666a4dadbecada049068e8e007db84e7))

## [2.2.0rc3] - 2026-06-09

### ✨ Added

- per-module AIO battery data as enumerable devices (#192) (#219) ([0bdeffe](https://github.com/dewet22/givenergy-modbus/commit/0bdeffe0fb1ee1217d1d311b8b8dac8830f27c16))
- content-staleness primitive for frozen-BMS detection (#91) ([667cd0d](https://github.com/dewet22/givenergy-modbus/commit/667cd0d0f17e51e5d44c7f7bf8a67f1eb36f2b79))

## [2.2.0rc2] - 2026-06-09

### ✨ Added

- #106 Phase 3 — serial reconciliation + Plant.serial_index (#216) ([e8da546](https://github.com/dewet22/givenergy-modbus/commit/e8da5461f95428802e27d572acf7b3cec74f6e0e))

### 🔄 Changed

- ⚠️ Breaking: remove unreliable first_battery_serial_number (#191) (#218) ([560754f](https://github.com/dewet22/givenergy-modbus/commit/560754f7ec8ccad9a47eb81602bc612a57442586))

### 🔧 Maintenance

- mark Phase 4 as shipped in plant-device-graph.md ([18fa6fe](https://github.com/dewet22/givenergy-modbus/commit/18fa6fe5576871173de5d0c552786271ff6d4a09))
- bump codecov/codecov-action from 6 to 7 (#217) ([d453cf6](https://github.com/dewet22/givenergy-modbus/commit/d453cf624320ce2e3c0c3224f1492d19b9ddd5e3))

## [2.2.0rc1] - 2026-06-07

### ✨ Added

- typed-device enumeration API — Plant.devices (#106 Phase 1) (#210) ([8fb5941](https://github.com/dewet22/givenergy-modbus/commit/8fb594141f7993c80ea1223142154766f880481b))
- RegisterCache.redact_serials() — share-safe cache export (#212) (#214) ([b41022a](https://github.com/dewet22/givenergy-modbus/commit/b41022a5456d0677c69cb877e542f5062aa4fbc8))
- model-aware write commands for ThreePhaseInverter (#203) (#215) ([e1ff30d](https://github.com/dewet22/givenergy-modbus/commit/e1ff30dcef3fa78617dc87003a407622b49fd022))

### 🔧 Maintenance

- ghbot convention, permission allowlist, and inbox hooks ([5224099](https://github.com/dewet22/givenergy-modbus/commit/5224099f4002286f6eac645b64cc9fec1f87d949))

## [2.1.6] - 2026-06-09

### ✨ Added

- RegisterCache.redact_serials() — share-safe cache export (#212, #214) ([7ce7c66](https://github.com/dewet22/givenergy-modbus/commit/7ce7c66afedb06d5e83c038f2abfa750c9401ad0))

### 🔄 Changed

- ⚠️ Breaking: remove unreliable first_battery_serial_number (#191) (#218) ([f08af87](https://github.com/dewet22/givenergy-modbus/commit/f08af87d9258bdb17f28b90c2af770445af47f80))

### 🔧 Maintenance

- ghbot convention, permission allowlist, and inbox hooks ([9dde868](https://github.com/dewet22/givenergy-modbus/commit/9dde868285ef5c0e85ca24cf6595078b4db63537))
- bump codecov/codecov-action from 6 to 7 (#217) ([9014003](https://github.com/dewet22/givenergy-modbus/commit/90140030eeac49e90f30c9a4071e54f780b72689))

## [2.1.5] - 2026-06-07

### ✨ Added

- support Python 3.11+ (lower floor from 3.14) ([e74786e](https://github.com/dewet22/givenergy-modbus/commit/e74786e5b0a05d6908bfb132ecc6893440b99490))
- model-specific command mixins — _ThreePhaseCommands + _EmsCommands (#75) ([c28e063](https://github.com/dewet22/givenergy-modbus/commit/c28e0634da899fc947ce307a3a2e2adec3c2d964))
- ingestion timestamps (#65), IR(0,60) skip-if-fresh (#196), all-zero bank rejection (#206) (#208) ([f47bd43](https://github.com/dewet22/givenergy-modbus/commit/f47bd43ea6c01bd199f72a1043444252f0bc3d37))

### 🔧 Maintenance

- fix PostToolUse hook matcher format in .claude/settings.json ([29d11e4](https://github.com/dewet22/givenergy-modbus/commit/29d11e44d7b48477c92475eb7f9a067913d5b023))
- stabilise capture-replay tests under load (#188) ([786bc11](https://github.com/dewet22/givenergy-modbus/commit/786bc11c6bfff84c82d1a1f3c781f75496c54e9a))
- add soak harness for IR(0,60) skip-if-fresh (#196) ([bb47e15](https://github.com/dewet22/givenergy-modbus/commit/bb47e1577aca63d60a4b14b3be75a348899b2f8a))

## [2.1.4] - 2026-06-05

### ✨ Added

- add p_pv, e_pv_day, battery_capacity_kwh to ThreePhaseInverter ([6924f63](https://github.com/dewet22/givenergy-modbus/commit/6924f63306a5505c28b15753c229fb5b07053c6f))

### 🐛 Fixed

- rename battery_power_cutoff → battery_reserve_soc, add set_battery_reserve_soc (#48) ([41425ce](https://github.com/dewet22/givenergy-modbus/commit/41425ce374e3dd8b88e4314e956b92d3f84e96af))
- write-register echo routed to inverter_address; AC/HYBRID_GEN1 writes now visible after refresh() (#187) ([5ae3b66](https://github.com/dewet22/givenergy-modbus/commit/5ae3b66ba0a80930ccbfc56b6bf51d464af6639b))

### 🔧 Maintenance

- add .deepsource.toml with Python 3.x runtime to reduce false positives ([cbb8ba2](https://github.com/dewet22/givenergy-modbus/commit/cbb8ba27572f29e8915dd0f9d245795b403f1fee))
- add register-doc audit tooling + hardware/firmware quirks reference ([e43b1a3](https://github.com/dewet22/givenergy-modbus/commit/e43b1a368f3709ca81d9388e227c5bcd20179568))
- correct inverter_address_for docstring — 0x11 is not identity-only on AC/HYBRID_GEN1 ([6730b12](https://github.com/dewet22/givenergy-modbus/commit/6730b120015781ac418de8c6bfa7bedb455fda35))

## [2.1.3] - 2026-06-03

### 🐛 Fixed

- tolerate unmapped enum values + gate Smart Load poll (#179, #180) (#181) ([b92c04b](https://github.com/dewet22/givenergy-modbus/commit/b92c04bd3f1a7f03f0cc3f976523d891ca6a34af))

### 🔧 Maintenance

- make main prek-clean (hook-coverage reconcile, not a ruff version skew) (#177) ([ad3e1b6](https://github.com/dewet22/givenergy-modbus/commit/ad3e1b61d19db867d072ec9d154c2e2b88d78426))
- autoupdate hook revs (ruff, mypy, uv-pre-commit) (#178) ([c81780b](https://github.com/dewet22/givenergy-modbus/commit/c81780b21b7f6ff5f8604604130ee80bd009ef83))

## [2.1.2] - 2026-06-03

### 🐛 Fixed

- rename e_inverter_out_total → e_pv_generation_total + battery_max_power None for unmapped DTC (#176) ([0aab325](https://github.com/dewet22/givenergy-modbus/commit/0aab325c3a39b0588fd15b56700e3f869cc81b1c))

### 🔧 Maintenance

- add v2.1 ecosystem release notes ([39c7480](https://github.com/dewet22/givenergy-modbus/commit/39c748014f1737a9e9d7fd42111665d2d62c483e))

## [2.1.1] - 2026-06-02

### 🐛 Fixed

- surface per-slot inverter status as raw hex code (#108) (#173) ([a96d091](https://github.com/dewet22/givenergy-modbus/commit/a96d09114413a967e32c59b1984da93fb9fe02cb))
- correct e_load_day mislabel; add e_consumption_today (#174) (#175) ([c2a33ee](https://github.com/dewet22/givenergy-modbus/commit/c2a33ee57a39815e3e033306687cb340ee1008b9))

## [2.1.0] - 2026-06-02

### 🐛 Fixed

- correct EMS per-slot status bitfield layout (#108) ([61eb0f0](https://github.com/dewet22/givenergy-modbus/commit/61eb0f04cff494545ebd1c3c362e5267689538dc))

## [2.1.0rc1] - 2026-06-02


## [2.1.0b15] - 2026-06-02

### ✨ Added

- add set_smart_load_slot_start/end/slot helpers ([d0c8caa](https://github.com/dewet22/givenergy-modbus/commit/d0c8caa1ea75fdb2a881c71dfd00a803e8fafdc9))
- register cross-correlation helpers (sentinel_devices + identify) ([6631d43](https://github.com/dewet22/givenergy-modbus/commit/6631d4397f125fdcdbdc241b31cdeacfc4388a76))

## [2.1.0b14] - 2026-06-02

### ✨ Added

- rename HR(199) + add smart_load_slot_1..10 decode Defs ([3f86f84](https://github.com/dewet22/givenergy-modbus/commit/3f86f84eed747732cdaa2313e0abc7f0e3e8adcd))

## [2.1.0b13] - 2026-06-02

### ✨ Added

- extend WRITE_SAFE_REGISTERS with app-confirmed registers (#48) ([6d5d964](https://github.com/dewet22/givenergy-modbus/commit/6d5d96486d9dc89ae4c84cebbec783bd3ab12d23))

### 🐛 Fixed

- drop spurious base-register alignment warning (#163) ([880ba13](https://github.com/dewet22/givenergy-modbus/commit/880ba132e374cb82b9e7f4434fa0b12a133e617b))

## [2.1.0b12] - 2026-06-02

### ✨ Added

- add DEBUG-level PDU logging to MockPlant ([c912de5](https://github.com/dewet22/givenergy-modbus/commit/c912de55d9f3eefd7e833d2a6e4781d4afa3f365))

## [2.1.0b11] - 2026-06-02

### 🐛 Fixed

- probe all LV battery slots; continue past absent/invalid slots ([a4ba870](https://github.com/dewet22/givenergy-modbus/commit/a4ba870fd5d131ad163418b4d7678f4b07b6ed74))

## [2.1.0b10] - 2026-06-02


## [2.1.0b9] - 2026-06-02

### ✨ Added

- MockPlant capture-seeded mock inverter + encode error-bit fix (#158 B-2) ([f28617a](https://github.com/dewet22/givenergy-modbus/commit/f28617a291bddd8d16f61f17258bc381d4891680))

## [2.1.0b8] - 2026-06-02

### 🐛 Fixed

- gate HR(300-359) load_config poll on AC-config-block models (#162) ([1d85d60](https://github.com/dewet22/givenergy-modbus/commit/1d85d60aa6e1e4b8361f91fdafe0bd0d34e2f15f))

## [2.1.0b7] - 2026-06-01

### 🐛 Fixed

- response CRC integrity + frame-aware capture redactor (#158) ([a06f97a](https://github.com/dewet22/givenergy-modbus/commit/a06f97a1ca88af91ef1dd5e7b2fdcec2836ed0d6))

## [2.1.0b6] - 2026-06-01

### 🐛 Fixed

- treat residential All-in-One as single-phase (#105) ([0bb591b](https://github.com/dewet22/givenergy-modbus/commit/0bb591bdcfdf5d5087cd445565de2aad094d0452))

## [2.1.0b5] - 2026-06-01

### 🐛 Fixed

- include device address + byte-swap in request CRC (#105) ([b85b33a](https://github.com/dewet22/givenergy-modbus/commit/b85b33a270088a54ab7d3fed3060ba67eca244b2))

### 🔧 Maintenance

- drop now-redundant FC 0x16 CRC override ([421f92b](https://github.com/dewet22/givenergy-modbus/commit/421f92b1134d8f5e2f03286c7a3a7c4d4395e276))

## [2.1.0b4] - 2026-06-01

### 🐛 Fixed

- refuse to poll without capabilities instead of guessing 0x32 (#105) ([ae0502c](https://github.com/dewet22/givenergy-modbus/commit/ae0502c6e6dcb9e02621150901842bf604e98041))
- warn when refresh_plant max_batteries is passed (now ignored) ([d1d6cf8](https://github.com/dewet22/givenergy-modbus/commit/d1d6cf899f96f48aef0dbf1c76aed3b3e2ccb550))
- keep refresh_plant_data as a deprecated raising stub ([e044541](https://github.com/dewet22/givenergy-modbus/commit/e0445414192301b74b7693cd464078e4dcc29ed5))

### 🔧 Maintenance

- consolidate CLAUDE.md into AGENTS.md as single source of truth (#155) ([55c411c](https://github.com/dewet22/givenergy-modbus/commit/55c411c87390d341e06655ddae0f4da0e2d8f2b7))
- pin detect-before-poll order in refresh_plant no-caps test ([16c2768](https://github.com/dewet22/givenergy-modbus/commit/16c2768bbc4f1b653c33e45b4a510f5d554f4af6))

## [2.1.0b3] - 2026-06-01

### ✨ Added

- add export_priority (HR311) and enable_eps (HR317) for AC inverters ([732643c](https://github.com/dewet22/givenergy-modbus/commit/732643c73d5e9be6e95b64d8f966cf03d2096a2d))

### 🐛 Fixed

- clamp zero month/day in to_datetime to prevent crash (#153) ([30f4a5f](https://github.com/dewet22/givenergy-modbus/commit/30f4a5f523a08b8e119e9d8326a8da2b725aefed))
- add HR311/317 to PDU write allowlist; validate AC setters ([d1c3634](https://github.com/dewet22/givenergy-modbus/commit/d1c3634ed0dc7e4fd05eb599ee50d7a35d1b5cb9))

## [2.1.0b2] - 2026-05-31

### ✨ Added

- add is_ac_coupled topology discriminator ([376e87b](https://github.com/dewet22/givenergy-modbus/commit/376e87b2bb52c1776ca1ff5ac0ad577e2ab7f16c))

### 🔧 Maintenance

- pin AC-limit register consistency, document 3ph gap (#75) ([9a8ee7b](https://github.com/dewet22/givenergy-modbus/commit/9a8ee7b050a2b1c1fc31062b5ff09ffe5aedde66))

## [2.1.0b1] - 2026-05-31

### ✨ Added

- route battery-energy registers by model, not live values (#76) ([85f49ce](https://github.com/dewet22/givenergy-modbus/commit/85f49ce09429e461ffd28acac5ebecc858b08de5))

### 🐛 Fixed

- re-apply low-risk model-layer fixes reverted from v2.0 (#74) ([a83f314](https://github.com/dewet22/givenergy-modbus/commit/a83f31465e8b8b6571910cef50d696189efd4c74))
- redact serials split across capture-frame boundaries (#117) ([1cecc03](https://github.com/dewet22/givenergy-modbus/commit/1cecc0396b809335ef5ae02d67ad9c3365624e02))

### 🔧 Maintenance

- clear actionable in-code TODOs ([a92818f](https://github.com/dewet22/givenergy-modbus/commit/a92818f49547136974f72c9ec8a42a57cf4e56ca))
- reconcile v2.1 roadmap with shipped reality (a3→a11) ([d3458e1](https://github.com/dewet22/givenergy-modbus/commit/d3458e1e4a06f30ab6ae6b7b1c359c19781ec5a7))

## [2.1.0a11] - 2026-05-31

### ✨ Added

- add plant_enabled boolean read-back for Flexi EMS control ([a4386d5](https://github.com/dewet22/givenergy-modbus/commit/a4386d51b1f1c787ba5cac15b9158746f060ac3b))

## [2.1.0a10] - 2026-05-30

### ✨ Added

- add EMS-named export slot setters for API parity ([341a595](https://github.com/dewet22/givenergy-modbus/commit/341a59590fc8927d0cd2ff647c5e1514b0c7a16e))

## [2.1.0a9] - 2026-05-30

### 🐛 Fixed

- raise refresh default budget to 2.0s/1 retry for contended buses ([7318590](https://github.com/dewet22/givenergy-modbus/commit/7318590979b0bbf01366541d02255ef184bf984a))

### 🔧 Maintenance

- bump uv to 0.11.17 to clear file-write advisory ([83ffa2d](https://github.com/dewet22/givenergy-modbus/commit/83ffa2d13c7048e259c4b4474f12ad45e6dff4cb))
- clarify physical measurement points for single-phase grid power registers ([961af80](https://github.com/dewet22/givenergy-modbus/commit/961af804e3b4df50ea70196e93b5632ee5d08f0d))

## [2.1.0a8] - 2026-05-30

### ✨ Added

- add per-endpoint EMS slot setters for API parity ([eea1e78](https://github.com/dewet22/givenergy-modbus/commit/eea1e78bdf29e961b357a50a526530306b79842a))

## [2.1.0a7] - 2026-05-30

### ✨ Added

- EMS plant-level charge/discharge/export write support ([925cdc2](https://github.com/dewet22/givenergy-modbus/commit/925cdc2478e1fca3d3b457050e8d8e2c87be694b))

### 🐛 Fixed

- recognise EMS serial format in is_valid_serial ([014095d](https://github.com/dewet22/givenergy-modbus/commit/014095d2ca5eeb1eaa5cf1c48e94d87801ee8bf6))

### 🔧 Maintenance

- golden-master classification/topology checks over captures ([8d55372](https://github.com/dewet22/givenergy-modbus/commit/8d55372b7a087dea9111aaae28e705c262e41f07))

## [2.1.0a6] - 2026-05-30

### ✨ Added

- expose per-attribute display precision derived from register scaling (#129) ([2dda112](https://github.com/dewet22/givenergy-modbus/commit/2dda1128d9dad66c2ff6dfec1bb6814e8955c70d))

## [2.1.0a5] - 2026-05-29

### ✨ Added

- read EMS rollup at detect time + sanity-check it (#109) ([918a33a](https://github.com/dewet22/givenergy-modbus/commit/918a33a00fc8356fb5e771526eeb76463f41ae58))
- preserve manufacture-date digits in serial redaction (#116) ([4661483](https://github.com/dewet22/givenergy-modbus/commit/4661483a6251583ef6b0205d7119ce2a9d95eb37))

### 🔄 Changed

- ⚠️ Breaking: raise RefreshPartiallySucceeded/RefreshFailed on partial/total poll failure (#125) ([3493dd1](https://github.com/dewet22/givenergy-modbus/commit/3493dd1656e98be4c39e264b1608ddf337fb58b9))

### 🐛 Fixed

- detect missing EMS rollup registers, not just missing cache (#111) ([9fb8786](https://github.com/dewet22/givenergy-modbus/commit/9fb8786a15cb59592d1ad11dbc394f1e91f11615))
- address inverter at its model-specific device address, not 0x32 (#119) ([0200292](https://github.com/dewet22/givenergy-modbus/commit/0200292d238cf2a6dbf86e0612631d389ea31848))

### 🔧 Maintenance

- add EMS/hybrid/AIO topology captures + per-plant READMEs (#120) ([1476beb](https://github.com/dewet22/givenergy-modbus/commit/1476beb82b49a08eafc3fb84093c692f3f8c46fe))
- run per-PR checks on Linux only, cross-OS on a weekly schedule ([c2bd2e1](https://github.com/dewet22/givenergy-modbus/commit/c2bd2e193858a01fbb6f564b9d23485bc1ce7553))
- add live device-address probe diagnostics (#119/#124) ([fb001cb](https://github.com/dewet22/givenergy-modbus/commit/fb001cb6027d1d6e5b49a435fee3eac9f90fd26b))

## [2.1.0a4] - 2026-05-28

### ✨ Added

- unified Inverter facade for EMS-managed plant topology (#98) ([4cb40b0](https://github.com/dewet22/givenergy-modbus/commit/4cb40b02948ef6d466b48c7ff84ca661f575c514))
- seed tests/fixtures/captures with real EMS-plant wire data (#103) ([5376582](https://github.com/dewet22/givenergy-modbus/commit/53765823fb7d4bc3a04987a91193465ed9e51ab4))

### 🐛 Fixed

- skip inverter-style HR/IR reads on EMS plant controllers (#93) ([cecd06d](https://github.com/dewet22/givenergy-modbus/commit/cecd06dbf54e47753f6929d177b169763f83711c))
- drop empty meter slots in detect() via Meter.is_valid() (#96) ([1c21bfa](https://github.com/dewet22/givenergy-modbus/commit/1c21bfa806a5130b7cdb25924cecce896ac7175a))
- exercise strip path with partial-padding serial in EMS rollup test (#102) ([57a6dcc](https://github.com/dewet22/givenergy-modbus/commit/57a6dccf784536a45c308e7d8256dd2183c11c86))
- extend redact() for EMS serials and IPv4 addresses (#99) ([ae4f84d](https://github.com/dewet22/givenergy-modbus/commit/ae4f84dc7b8831be62d7d08f2dcac377ce72b079))

### 🔧 Maintenance

- add §2 back-reference on a5 to mirror the a4 stretch note ([721d904](https://github.com/dewet22/givenergy-modbus/commit/721d9042cecd66364bb9a252592e25f4eeffe1aa))

## [2.1.0a3] - 2026-05-27

### 🔄 Changed

- enable mypy check_untyped_defs for production code ([ace9701](https://github.com/dewet22/givenergy-modbus/commit/ace970188008a5617b0a7bad9dc48536ebdff81d))

### 🔧 Maintenance

- fetch full git history in release workflow so CHANGELOG generator works ([2f446b7](https://github.com/dewet22/givenergy-modbus/commit/2f446b7c1554b2bb9028c1ca2e5e6d965d8f10b7))
- sketch v2.1 release roadmap as a chain of small alphas ([43ec1c4](https://github.com/dewet22/givenergy-modbus/commit/43ec1c479bdcb72cb89f3e3b03eb5523da8e253d))
- use absolute LICENSE URL so include-markdown resolves it under docs/ ([e11b298](https://github.com/dewet22/givenergy-modbus/commit/e11b29843898063ea81523a7442dcdada071e496))
- build into envtmpdir so twine checks only the current run's artifacts ([f6ae7a7](https://github.com/dewet22/givenergy-modbus/commit/f6ae7a72aeef0c35fc8c6bcfe855076e4ad3d17a))
- escalate unawaited-coroutine and unraisable warnings to errors ([c169c02](https://github.com/dewet22/givenergy-modbus/commit/c169c023ccef49cb2c934f15921bd64b8927c371))
- update roadmap to reflect what shipped in 2.1.0a3 ([afc8526](https://github.com/dewet22/givenergy-modbus/commit/afc852626bcf09bb4dae3ad8f46997d2e3a8854f))

## [2.1.0a2] - 2026-05-27

First 2.1 alpha. Spans all work on the `v2.1` branch since it diverged
from `main` at the v2.0.0 release, so includes equivalents of every
patch shipped in the v2.0.1–v2.0.4 maintenance line as well as the v2.1
feature work.

### ✨ Added

- Client.detect(prior=) for fast restarts; serialisable PlantCapabilities ([811a143](https://github.com/dewet22/givenergy-modbus/commit/811a1438b5db59a806327bf6e265707021689827))
- add tx_jitter knob to disperse producer bursts (#71) ([d5f4337](https://github.com/dewet22/givenergy-modbus/commit/d5f433771f2d52071f8c8197bfa239f1512813ad))

### 🔄 Changed

- ⚠️ Breaking: rename work_time_total to work_time_total_hours ([9b737d9](https://github.com/dewet22/givenergy-modbus/commit/9b737d9af40953e5dea39203ceffaac1c5553dc8))
- ⚠️ Breaking: migrate PlantCapabilities to Pydantic v2 (#72) ([52caaf0](https://github.com/dewet22/givenergy-modbus/commit/52caaf058ddbebd58e0ae6ebc9ced80f9f7828bf))
- ⚠️ Breaking: migrate RegisterDefinition to Pydantic v2 (#73) ([f83928e](https://github.com/dewet22/givenergy-modbus/commit/f83928ed6d0c84815e714a0300e37206c0f2eabc))

### 🐛 Fixed

- address #81 review feedback (BCU drift, address coercion, docs) ([46ddfae](https://github.com/dewet22/givenergy-modbus/commit/46ddfaec6c6d4154cae2b0865b9fe6c2974ef9a4))
- document and bound work_time_total unit (#84) ([757c2c9](https://github.com/dewet22/givenergy-modbus/commit/757c2c9ed33cb7b9595fae3f73cc78ece87c0430))
- suppress out-of-bounds register values instead of passing through (#82) ([151d7ff](https://github.com/dewet22/givenergy-modbus/commit/151d7ff8dc5af648313e1102f31abea4100653ee))
- discard Pattern A IR(0,60) responses before they reach the cache (#78) ([9b3c490](https://github.com/dewet22/givenergy-modbus/commit/9b3c4908940b4cb84fd69dcf56c6838a2a74733f))
- accept v2.0.0 PlantCapabilities payloads in from_dict() ([2c8327d](https://github.com/dewet22/givenergy-modbus/commit/2c8327deb6ca30931b8bfb0b221ada99145bffbe))
- coerce bcu_stacks tuple entries to int in from_dict() ([00152b6](https://github.com/dewet22/givenergy-modbus/commit/00152b66b69fee40e2d054c7ee4ba8bfaa467cf7))
- harden from_dict against int device_type and null list fields ([3cb7cf9](https://github.com/dewet22/givenergy-modbus/commit/3cb7cf91f8f59451b6cefef86981f777eb29ea02))
- include error flag in WriteHoldingRegister equality (with unskipped tests) ([e8f289c](https://github.com/dewet22/givenergy-modbus/commit/e8f289cd7e8967dd0eab7a7c78c34f5d3a3e219c))
- harden against malformed-frame DoS cases (#88) ([6555bea](https://github.com/dewet22/givenergy-modbus/commit/6555bea11f98cc0666a24c390ebb479d5f177d57))
- refine review feedback on #88 hardening ([a82f432](https://github.com/dewet22/givenergy-modbus/commit/a82f432386998cd149c0f304f9f40296d9edba49))
- guard p_pv()/e_pv_day() against None inputs (#85) (#92) ([962951a](https://github.com/dewet22/givenergy-modbus/commit/962951a60da0c0a009d8738cf6c4ea8fa222a81f))
- address gemini-code-assist feedback on PR #94 ([aee7990](https://github.com/dewet22/givenergy-modbus/commit/aee79900405e48c9abc196864fc2503a8b882dab))

### 🔧 Maintenance

- add post-v2.0 improvement plan + correct stale #66 reference ([39c14d4](https://github.com/dewet22/givenergy-modbus/commit/39c14d464f274ca07cf5d4596723aca925fe2919))
- reframe section 1 of plan as model-aware vs PDU-level ([198a86f](https://github.com/dewet22/givenergy-modbus/commit/198a86f7b7678bb0c6fb674ad3324ea5087f7dcf))
- add offline wire-capture replay harness (#82) ([7f72c97](https://github.com/dewet22/givenergy-modbus/commit/7f72c97b5ae492ea0cb85287c1361b3c5f2b6396))
- cover Model-instance passthrough in from_dict() _device_type ([1719521](https://github.com/dewet22/givenergy-modbus/commit/17195210e8dd94a5832b9a41e3387371c6b6a017))
- clarify write PDU hashability scope ([6c0f808](https://github.com/dewet22/givenergy-modbus/commit/6c0f808d45951cc61b3868b6278cbae0bc7ac398))
- bump the uv group across 1 directory with 2 updates (#77) ([79c46ad](https://github.com/dewet22/givenergy-modbus/commit/79c46adf45859102a55404de3de38bf47fc8a206))
- cross-reference open-giv/bms-analysis and document TCP-cache layering ([08b0195](https://github.com/dewet22/givenergy-modbus/commit/08b0195d942f086a91449e9bf1de8f5a6af51822))
- close leaked Queue.put coroutine in tx-queue-full timeout test ([cba5f7a](https://github.com/dewet22/givenergy-modbus/commit/cba5f7afaf1304e28bccac0f90a3e9e5a68fc9dd))
- pin actions-gh-pages to v4.1.0 for Node 24 runtime ([b3c0fd5](https://github.com/dewet22/givenergy-modbus/commit/b3c0fd5006fe64ea1698ecb43eea35923b8caacc))
- hoist ValidationError import to module top per coderabbit nit ([58f1504](https://github.com/dewet22/givenergy-modbus/commit/58f1504e52bb4b0fa290571a47503cfb1013d87d))

## [2.0.0] - 2026-05-22

### 🔧 Maintenance

- enrich cli section of v2.0 release notes with v1.0 ecosystem story ([e87c8fe](https://github.com/dewet22/givenergy-modbus/commit/e87c8fe3ad730fc488feb2e6df55130a7b891f13))

## [2.0.0rc1] - 2026-05-19

### ✨ Added

- support prerelease stage transitions in release.py bump ([00ce5c3](https://github.com/dewet22/givenergy-modbus/commit/00ce5c3069faa16d3c772eb38cef768e6044970e))

## [2.0.0a6] - 2026-05-15

### 🔧 Maintenance

- address Gemini review on Converter.int32 and Converter.bitfield ([67af9c8](https://github.com/dewet22/givenergy-modbus/commit/67af9c80b82c9986cd4c2aa487849984faa422ce))

## [2.0.0a5] - 2026-05-15

### 🔧 Maintenance

- bring Codacy-equivalent coverage in-house; suppress noise ([945641a](https://github.com/dewet22/givenergy-modbus/commit/945641a5c1d1b56ecc62d1a05eec4291b60f754e))

## [2.0.0a4] - 2026-05-15

### ✨ Added

- add retry_delay knob and complete late-arrival wire-skip optimisation ([522795d](https://github.com/dewet22/givenergy-modbus/commit/522795d1c9ebd4727b71bc4c0762c61480ad4626))

## [2.0.0a3] - 2026-05-15

### 🐛 Fixed

- drop incoherent-bank discard log from WARNING to DEBUG ([1238975](https://github.com/dewet22/givenergy-modbus/commit/1238975cd96342d65dc5052d3adfb3bdbc047245), @dewet22)

## [2.0.0a2] - 2026-05-15

### 🐛 Fixed

- quieten bounds-violation logs and exempt all-zero raw banks ([a4501d7](https://github.com/dewet22/givenergy-modbus/commit/a4501d78a6bc78979126cbd18b66ae8587251b42), @dewet22)
- thread timeout/retries through refresh_plant() post-detect ([260af42](https://github.com/dewet22/givenergy-modbus/commit/260af4272817aaf77bab2f1f609babd969d2374a), @dewet22)
- use address-prefixed byte-swapped CRC for FC 0x16 requests ([a5b0b2c](https://github.com/dewet22/givenergy-modbus/commit/a5b0b2c036eeb26445e2ddf2085a11c66e8c1fa6), @dewet22)
- make Client.connect() idempotent and reset _shutting_down ([6c56889](https://github.com/dewet22/givenergy-modbus/commit/6c56889c68c63d323b5ce70ddf15b86345e1c61d), @dewet22)

### 🔧 Maintenance

- switch PyPI publishing to OIDC; add publish-tag.yml recovery workflow ([27a1dc4](https://github.com/dewet22/givenergy-modbus/commit/27a1dc4ad2604e72ed63feb10715bc11127d2917), @dewet22)
- fold republish-tag mode into release.yml ([759a04e](https://github.com/dewet22/givenergy-modbus/commit/759a04e357a280bf255b71b9f486b1a2371aebfc), @dewet22)

## [2.0.0a1] - 2026-05-14

A chunky update, incorporating a lot of the differences that GivTCP developed and introduced during the extended time being forked away. Kudos and credit to @britkat1980 for all the effort that I could crib from.

### ✨ Added

**New device models** — all modelled as siblings of `SinglePhaseInverter` / `Battery`, with `from_register_cache()` constructors and typed fields:

- `ThreePhaseInverter` for three-phase models (HR/IR 1000–1420), including grid protection limits, derating curves, per-phase measurements, EPS/backup mode, energy counters, slot registers, and `force_charge_enable` / `battery_maintenance_mode` ([09e37f0](https://github.com/dewet22/givenergy-modbus/commit/09e37f07174faa437e3d2cb236422c95b265112a), [95aba95](https://github.com/dewet22/givenergy-modbus/commit/95aba95), @dewet22)
- `Bcu` and `Bmu` model classes for HV battery stacks (AIO / HV Gen3 / AIO-Hybrid systems) ([ee15702](https://github.com/dewet22/givenergy-modbus/commit/ee1570282ecdc170347fec4cb09ece6f6f78a980), @dewet22)
- `Meter` and `MeterProduct` model classes for external meter slaves at addresses `0x01`–`0x08`, read via FC 0x04 and FC 0x16 respectively ([c6d3a0a](https://github.com/dewet22/givenergy-modbus/commit/c6d3a0a9aef54c7518daa32cb98f929465ea7468), @dewet22)
- `Ems` model for EMS plant status and configuration registers ([3621938](https://github.com/dewet22/givenergy-modbus/commit/36219386c8b40d08c6c0b1106faa2a8e10e53b96), @dewet22)
- `Gateway` and `Gateway2` models with `select_gateway()` for automatic firmware-version-based dispatch ([752160a](https://github.com/dewet22/givenergy-modbus/commit/752160afd6826a1233df7a9e8e6d997dfc65c764), @dewet22)
- `select_inverter(model, register_cache)` returns `SinglePhaseInverter | ThreePhaseInverter` based on device type ([071c755](https://github.com/dewet22/givenergy-modbus/commit/071c755), @dewet22)

**Plant and client lifecycle:**

- `PlantCapabilities` dataclass captures full device topology from `detect()`: device type, inverter address, LV battery / meter / HV BCU device addresses ([ffa78fc](https://github.com/dewet22/givenergy-modbus/commit/ffa78fc), @dewet22)
- `Client.detect()` for one-time device and peripheral discovery; `Client.refresh()` for fast IR measurement polling; `Client.load_config()` for HR configuration reads — replacing the old `refresh_plant_data()` monolith ([ffa78fc](https://github.com/dewet22/givenergy-modbus/commit/ffa78fc), [9936e98](https://github.com/dewet22/givenergy-modbus/commit/9936e98), @dewet22)
- Typed plant accessors — `plant.inverter`, `plant.batteries`, `plant.hv_stacks`, `plant.meters`, `plant.ems`, `plant.gateway` — all dispatch via `capabilities` rather than hardcoded device-address arithmetic ([9936e98](https://github.com/dewet22/givenergy-modbus/commit/9936e98), @dewet22)

**Commands:**

- `SlotMap` frozen dataclass for model-driven slot register routing; all slot setters now accept `slot_map: SlotMap = SINGLE_PHASE_SLOTS` — three-phase callers pass `plant.inverter.slot_map` ([a0c50e3](https://github.com/dewet22/givenergy-modbus/commit/a0c50e3), @dewet22)
- New command helpers: `set_battery_pause_mode`, `set_pause_slot`, `set_ac_charge`, `set_force_charge`, `set_force_discharge`, `set_enable_rtc`, `set_active_power_rate`, `set_battery_charge_limit_ac`, `set_battery_discharge_limit_ac`, `set_ems_plant`, `set_export_slot` ([8ca0b75](https://github.com/dewet22/givenergy-modbus/commit/8ca0b75), @dewet22)

**Register coverage and converters:**

- `MR` register namespace and `ReadMeterProductRegisters` PDU (FC 0x16) for meter product identification registers ([ef89324](https://github.com/dewet22/givenergy-modbus/commit/ef89324adc19996cbdb2f621ed848649ab822449), @dewet22)
- `resolve_model(dtc, arm_fw)` for firmware-version-aware device model resolution ([09dea7b](https://github.com/dewet22/givenergy-modbus/commit/09dea7b436fb2df11827c6d11c1f65646b6cd623), @dewet22)
- Extended `Model` enum: `HYBRID_GEN1/2/3/4`, `HYBRID_HV_GEN3`, `ALL_IN_ONE_HYBRID`, `POLAR`, `EMS_COMMERCIAL`, `AIO_COMMERCIAL`; existing single-character `Model(dtc)` lookups are unchanged ([09dea7b](https://github.com/dewet22/givenergy-modbus/commit/09dea7b436fb2df11827c6d11c1f65646b6cd623), @dewet22)
- New converters: `C.int32`, `C.bitfield`, `C.hexfield`, `C.gateway_version`, `C.nominal_voltage`, `C.nominal_frequency`, `C.inverter_fault_code` ([80a457d](https://github.com/dewet22/givenergy-modbus/commit/80a457da7ee3295e6a5d569fd890ea4c88b37b89), [5b43be4](https://github.com/dewet22/givenergy-modbus/commit/5b43be4), @dewet22)
- New enums: `WorkMode`, `Certification`, `InverterType`, `Generation`, `Phase`, `MeterStatus`, `BatteryMaintenance` ([80a457d](https://github.com/dewet22/givenergy-modbus/commit/80a457da7ee3295e6a5d569fd890ea4c88b37b89), [95aba95](https://github.com/dewet22/givenergy-modbus/commit/95aba95), @dewet22)
- `inverter_fault_messages` field on `SinglePhaseInverter` decodes the HR(223/224) bitmask into a list of active fault name strings ([5b43be4](https://github.com/dewet22/givenergy-modbus/commit/5b43be4), @dewet22)
- `min`/`max` physical bounds on `RegisterDefinition` for out-of-range detection across all register LUTs ([5e55be0](https://github.com/dewet22/givenergy-modbus/commit/5e55be0), @dewet22)
- accept mode parameter in set_calibrate_battery_soc ([8139304](https://github.com/dewet22/givenergy-modbus/commit/8139304b373625fcf13e52a90328e0eb50876c1c), @dewet22)
- add slots 3-10 write commands and model-aware SlotMap dispatch ([e7a88d0](https://github.com/dewet22/givenergy-modbus/commit/e7a88d02e01c4d101c145a3d2d49fcedf5c51f3f), @dewet22)
- per-model register block dispatch in load_config() and refresh() ([1568038](https://github.com/dewet22/givenergy-modbus/commit/1568038c7243a49ef410033210690b7445bbf822), @dewet22)
- per-commit and per-push overrides for the changelog bot ([2eb890a](https://github.com/dewet22/givenergy-modbus/commit/2eb890adc8e81dc2df93df3eadee913efc3b13a4), @dewet22)
- support prerelease and finalize bumps in release workflow ([743f0e5](https://github.com/dewet22/givenergy-modbus/commit/743f0e5bba9a54a89cc004093c1bde126499289c), @dewet22)

### 🔄 Changed

- `Inverter` renamed to `SinglePhaseInverter`; `select_inverter()` is now the recommended constructor — it returns the right concrete type based on device model. `Inverter` remains importable as a deprecated alias ([071c755](https://github.com/dewet22/givenergy-modbus/commit/071c755), @dewet22)
- Renamed `slave_address` → `device_address` across PDUs, and the matching capability fields on `PlantCapabilities` (`inverter_slave` → `inverter_address`, `meter_slaves` → `meter_addresses`, `lv_battery_slaves` → `lv_battery_addresses`, `bcu_slaves` → `bcu_stacks`) and `HvStack` (`slave_address` → `device_address`), aligning with Modbus.org's 2020 terminology update. Legacy names remain as deprecation-warning aliases ([#61](https://github.com/dewet22/givenergy-modbus/pull/61), @dewet22)
- `Plant.update()` validates each incoming register bank before committing; banks with an invalid serial number (e.g. all-zero padding from an absent battery slot) are silently discarded rather than written into the cache ([82ba7fc](https://github.com/dewet22/givenergy-modbus/commit/82ba7fc), @dewet22)
- Bounds violations on physical measurements are logged at ERROR level and currently still committed — enforcement (discard-on-violation) follows in a future release once the bounds have been validated in production (see [#57](https://github.com/dewet22/givenergy-modbus/issues/57)) ([5e55be0](https://github.com/dewet22/givenergy-modbus/commit/5e55be0), @dewet22)

### 🐛 Fixed

- `Converter.timeslot` now returns `None` for raw register value `60` — a hardware sentinel for an unset slot that previously caused `ValueError: minute must be in 0..59` ([f93f872](https://github.com/dewet22/givenergy-modbus/commit/f93f872), @dewet22)
- `Client.one_shot_command()` no longer calls `connect()` internally — calling it on an already-connected client was opening a second TCP connection, spawning duplicate consumer/producer tasks, and causing both tasks to race for reads on the same `StreamReader`, permanently breaking the connection ([2b33e61](https://github.com/dewet22/givenergy-modbus/commit/2b33e61), @dewet22)
- use dict.get() in nominal_voltage/nominal_frequency to avoid IndexError on unknown option ([b5446a2](https://github.com/dewet22/givenergy-modbus/commit/b5446a2c9b560fe9cf8a2b727b73fb7209da0329), @dewet22)
- remove implicit connect() from one_shot_command ([87d42bf](https://github.com/dewet22/givenergy-modbus/commit/87d42bfdfc3e08388a3679a2769efafa5bea31c8), @dewet22)
- whitelist battery pause registers 318-320 in WRITE_SAFE_REGISTERS ([9824e3b](https://github.com/dewet22/givenergy-modbus/commit/9824e3b825dfa693eb326b36fc199277a5aafc46), @dewet22)
- add docstrings to deprecated slot wrappers; narrow types in slot tests ([0038349](https://github.com/dewet22/givenergy-modbus/commit/0038349737204615bf5a92b357267e73f4f94c5d), @dewet22)
- split three-phase HR 1060-1124 load into two ≤60-register reads ([31bce62](https://github.com/dewet22/givenergy-modbus/commit/31bce6216505150050a7159bb1bf5729fe6cbb08), @dewet22)
- read/write CHANGELOG.md as UTF-8 explicitly ([e4296d0](https://github.com/dewet22/givenergy-modbus/commit/e4296d01ebaad9cdca4830d7666471e01a310c86), @dewet22)
- tighten loose ends spotted by Codacy + CodeRabbit + Gemini ([f2e4013](https://github.com/dewet22/givenergy-modbus/commit/f2e401398bd12c62f7b1724f9c9e646d50ed161a), @dewet22)

### ⚠️ Deprecated

- `Inverter` — use `SinglePhaseInverter` directly, or `select_inverter()` to get the correct type for a given device
- `commands.enable_charge()` / `disable_charge()` — use `set_enable_charge(bool)` instead
- `commands.enable_discharge()` / `disable_discharge()` — use `set_enable_discharge(bool)` instead
- `slave_address` kwarg/attribute on PDUs and `slave_address` on `HvStack` — use `device_address`. `PlantCapabilities.inverter_slave` / `meter_slaves` / `lv_battery_slaves` / `bcu_slaves` — use `inverter_address` / `meter_addresses` / `lv_battery_addresses` / `bcu_stacks`. All emit `DeprecationWarning` on access

### 🔧 Maintenance

- add AGENTS.md with accurate architecture and dependency info ([d7bc6a2](https://github.com/dewet22/givenergy-modbus/commit/d7bc6a26af689ed66e8d5453105cc3a6c172e642), @dewet22)
- add logo; rationalise badges; fix Python capitalisation in blurb ([6c4ef4d](https://github.com/dewet22/givenergy-modbus/commit/6c4ef4d234213196c4fd95d4eca130fa7c8e319d), @dewet22)
- add coverage for deprecation alias, slot maps, getter branches, and BatteryMaintenance ([f3c3842](https://github.com/dewet22/givenergy-modbus/commit/f3c3842963d928aeba72b135af50328c1aae0c9e), @dewet22)
- add .bandit INI file to exclude tests/ from bandit scan ([f153a30](https://github.com/dewet22/givenergy-modbus/commit/f153a30fa7917827a9364a75bbd3524d3bda0630), @dewet22)
- update usage guide, README, CONTRIBUTING, and add CLAUDE.md ([f4f0ee4](https://github.com/dewet22/givenergy-modbus/commit/f4f0ee469c7089ee605cc0b660f6a44bbf37482d), @dewet22)
- purify Converter class and backfill three-phase/EMS register fields ([851d4a9](https://github.com/dewet22/givenergy-modbus/commit/851d4a9e6d2cd42dc85ae5e66d7095577b30876e), @dewet22)
- add architecture overview with topology and component diagrams ([7a7eca4](https://github.com/dewet22/givenergy-modbus/commit/7a7eca43b05210e937a96d073c277033cad6109e), @dewet22)
- add load_config/refresh dispatch tests; drop email from CLAUDE.md ([da4d218](https://github.com/dewet22/givenergy-modbus/commit/da4d218322232173b491f715f21ff51fbd1e04d8), @dewet22)

## [1.3.0] - 2026-05-13

### 🔧 Maintenance

- notify downstream consumers on release via repository_dispatch (#53) ([2a03623](https://github.com/dewet22/givenergy-modbus/commit/2a036231236f681451eb395ce87fe89ad3377488), @dewet22)

### 🐛 Fixed

- prevent deadlock after inverter maintenance disconnect (#54) ([4469b7a](https://github.com/dewet22/givenergy-modbus/commit/4469b7af7713c9cfffef95e072acf9f3c38f5ca5), @dewet22)

## [1.2.0] - 2026-05-11

### 🔄 Changed

- rewrite with commit attribution and full history backfill ([1fbf3c2](https://github.com/dewet22/givenergy-modbus/commit/1fbf3c2009a4c0b63b0ab9017c6c926c9686cf00), @dewet22)
- Update givenergy_modbus/model/battery.py ([128e3ba](https://github.com/dewet22/givenergy-modbus/commit/128e3ba83ec7be4e5fa3f52462c0a80d37dd6cec), @dewet22)
- fix off-by-one and replace assert in Plant.number_batteries ([75f8425](https://github.com/dewet22/givenergy-modbus/commit/75f842524105936f0e3b7d5d8b64ef137171e465), @dewet22)

### 🐛 Fixed

- stop ValueError on battery decode aborting number_batteries (#49, #51) ([27e97b3](https://github.com/dewet22/givenergy-modbus/commit/27e97b36130f938d0d2c2fa1f921fe034c9be16e), @dewet22)
- downgrade CRITICAL shutdown logs on intentional client.close() (#50) ([d21cf66](https://github.com/dewet22/givenergy-modbus/commit/d21cf665011a1ab954c2db1eb2898a3aa10b105d), @dewet22)
- drop battery_soc_reserve=100 from set_mode_storage (#27) ([a6e5a1f](https://github.com/dewet22/givenergy-modbus/commit/a6e5a1f3f8860e90e01791ac776ee143dcc5e8a8), @dewet22)
- keep parens around multi-exception except for py313 compatibility ([cd40d2f](https://github.com/dewet22/givenergy-modbus/commit/cd40d2f2a4773686f89139de729acf574b0db531), @dewet22)
- append every commit on push to [Unreleased], not just head_commit ([5ea934d](https://github.com/dewet22/givenergy-modbus/commit/5ea934dcc224fdcd101dff627c461cb410a3fbcd), @dewet22)

### 🔧 Maintenance

- align with usb_device_inserted field name retained by Codacy revert ([a471c9a](https://github.com/dewet22/givenergy-modbus/commit/a471c9a49e115aa9902d28cef6899dd30d53fd90), @dewet22)

## [1.1.2] - 2026-05-11

### 🔧 Maintenance

- replace tag-triggered release with workflow_dispatch ([dc78952](https://github.com/dewet22/givenergy-modbus/commit/dc789525805118aa881736ea4564cb61d207d188), @dewet22)
- add Dependabot GitHub Actions version tracking ([e1680f9](https://github.com/dewet22/givenergy-modbus/commit/e1680f9cb597b4cea7d5f9f1526890d0c67ceae6), @dewet22)

## [1.1.1] - 2026-05-11

### 🔧 Maintenance

- downgrade codecov upload failure to warning ([12a3085](https://github.com/dewet22/givenergy-modbus/commit/12a30859f38966d3b9c82d32e3cf9769d8919661), @dewet22)

### 🔄 Changed

- migrate from Poetry to uv for dependency management ([c8c6156](https://github.com/dewet22/givenergy-modbus/commit/c8c615619f869bbc1f615f5fc992554cd7778a49), @dewet22)

### 🐛 Fixed

- handle ConnectionResetError when closing client connection ([b7109f1](https://github.com/dewet22/givenergy-modbus/commit/b7109f1f11d4330ef872108aa191c429de3e144d), @dewet22)

## [1.1.0] - 2026-05-09

### 🔄 Changed

- modernise type annotations and fix bandit/prek hooks ([6d8c50f](https://github.com/dewet22/givenergy-modbus/commit/6d8c50f99779bf744e1473cef4b2094a023aa95b), @dewet22)
- bump inverter model to 1.1.0: new registers, computed battery_capacity_kwh, enum fix ([23b9cb8](https://github.com/dewet22/givenergy-modbus/commit/23b9cb80bd1446ef1d00d2f9f3af59bab7d10ce5), @dewet22)

## [1.0.2] - 2026-05-09

### 🔄 Changed

- remove unnecessary fail-fast: false from release workflow ([2b65001](https://github.com/dewet22/givenergy-modbus/commit/2b6500157737ec58606979d3bb2e1c5b4f47ac15), @dewet22)
- use Python 3.14 as default; fix __version__ when package not installed ([f46a4a4](https://github.com/dewet22/givenergy-modbus/commit/f46a4a41b7cf3dd21fe5e0ec9015f14e297272a2), @dewet22)
- update ruff target-version to py314 ([867b90a](https://github.com/dewet22/givenergy-modbus/commit/867b90a69e7cb2b76ed7824debeb468977fde805), @dewet22)
- update docs for v1.0.0 API ([bd21ab5](https://github.com/dewet22/givenergy-modbus/commit/bd21ab5833962797516b26f237845ef0d531a87e), @dewet22)
- update root-level docs and config ([3935f9d](https://github.com/dewet22/givenergy-modbus/commit/3935f9d2efb12ac3b0557b2e6745943f728ca848), @dewet22)

## [1.0.1] - 2026-05-09

### 🔄 Changed

- move docs publish to after pypi release in release workflow ([ffc0b13](https://github.com/dewet22/givenergy-modbus/commit/ffc0b133c814cf288f704452af05d2f91417ec81), @dewet22)
- Set package-ecosystem to 'pip' in dependabot config ([93228e6](https://github.com/dewet22/givenergy-modbus/commit/93228e6a601e15709dae7336436f6914ca4e2f0a), @dewet22)
- update poetry.lock to resolve 32 dependabot alerts ([d396420](https://github.com/dewet22/givenergy-modbus/commit/d3964209fc9c63a4e0ef67430de28bc37a78c2c3), @dewet22)
- bump all GitHub Actions to current versions ([e83b8b1](https://github.com/dewet22/givenergy-modbus/commit/e83b8b1df9ea15e2633a4312a100754521f8e418), @dewet22)
- fix release workflow: remove invalid fail_ci_if_error, use skip-existing ([075a7dd](https://github.com/dewet22/givenergy-modbus/commit/075a7dd10a050ec8d0b206e75ad227495eb14760), @dewet22)
- update README for v1.0.0 API ([f54fbcb](https://github.com/dewet22/givenergy-modbus/commit/f54fbcb8c3a2b4508cb77abc64abdad33963b62f), @dewet22)
- credit pymodbus as inspiration in README ([14103c8](https://github.com/dewet22/givenergy-modbus/commit/14103c810070bdbe1c3d25ebc8aa37d9dbd2b5f8), @dewet22)
- migrate to prek, remove stale tooling, clean up post-1.0 ([adcfe87](https://github.com/dewet22/givenergy-modbus/commit/adcfe8716559a46ec0d3d33ab6b97b8d94a42fcc), @dewet22)
- fix release workflow: Linux-only publish steps, fail-fast false ([db01aaa](https://github.com/dewet22/givenergy-modbus/commit/db01aaa9ce71ddafe726f63d89b0390ad9b2efd7), @dewet22)

## [1.0.0] - 2026-05-09

A completely different approach to this library, handling comms in an asynchronous thread to avoid the old synchronous blocking and polling strategy. That started a rabbit hole of largely re-doing the entire architecture.

### ✨ Added

- New asyncio `Client` with long-lived connections, producer/consumer task pair, and `Future`-based response tracking — replaces the old synchronous `GivEnergyClient`.
- Passive monitoring mode: listen-only client that observes traffic without sending commands.
- `Plant.update(pdu)` for incremental state updates from incoming PDU responses; `Plant` now dynamically discovers the number of attached batteries.
- Comprehensive holding register coverage: all HR(0–300+) mapped and typed, including `charge_slot_2`, `battery_discharge_mode`, `battery_calibration_stage`, `modbus_address`, `modbus_version`, `system_time`, `enable_60hz_freq_mode`, `enable_drm_rj45_port`, `inverter_reboot`, and ~30 additional fields.
- Virtual aggregates: `p_pv_power`, `e_pv_total`, and related computed fields.
- Custom exception hierarchy for richer, typed error handling.
- Community contributions: inverter register additions from @holdestmade and @dominic.

### 🔄 Changed

- PDUs now encode and decode themselves; `Framer` refactored to pass raw frames to the callback and invoke it on decode failure as well as success.
- `RegisterCache` bound to an explicit slave address; sanity-check gates stale or malformed PDU updates.
- Registers refactored to plain data containers; behaviour (validation, scaling, conversion) moved into `Inverter` and `Battery` models.
- `Coordinator` renamed to `Client`; network layer folded into the same class.
- `TimeSlot` moved to the model package.
- Python 3.9+ minimum (Python 3.7 and 3.8 dropped).
- modernisation phases 1 & 2: Python 3.13+, ruff, drop legacy tooling ([18ca4dc](https://github.com/dewet22/givenergy-modbus/commit/18ca4dc1c34fb2308910a87c5250c0e2f5bed131), @dewet22 🎉)
- modernisation phase 3: pydantic v2 migration ([98b89fd](https://github.com/dewet22/givenergy-modbus/commit/98b89fde6cbe99dbed1e7458de445d736884e4a1), @dewet22)
- modernisation phase 4: remove arrow and bump2version deps ([ee6b5c0](https://github.com/dewet22/givenergy-modbus/commit/ee6b5c03319858c7595888d185270e7ac1f940cd), @dewet22)
- modernisation phase 5: type annotation modernisation ([568a722](https://github.com/dewet22/givenergy-modbus/commit/568a72260df01882a5134186a2eaf9428383196b), @dewet22)
- modernisation phase 6: CI/CD update ([142be88](https://github.com/dewet22/givenergy-modbus/commit/142be88ed296b09fb2aade5938c101c276bfe0f0), @dewet22)
- note missing Gen 2 (EA prefix) inverter model support ([cd131bb](https://github.com/dewet22/givenergy-modbus/commit/cd131bba4561941a8536d990896c61e6b5296567), @dewet22)
- fix CI failures on Python 3.13/3.14 ([450e2dc](https://github.com/dewet22/givenergy-modbus/commit/450e2dc574e41de953374ad8dfc3bea242522e64), @dewet22)
- bump outdated dev/test dependencies ([8cce166](https://github.com/dewet22/givenergy-modbus/commit/8cce166939de9309edf55786ed110c54a0b753c4), @dewet22)
- bump mypy to ^2.0.0 and fix newly surfaced type errors ([24c64ad](https://github.com/dewet22/givenergy-modbus/commit/24c64ad5c3225172c7f7b579f89e92d2acb8d3de), @dewet22)
- fix mkdocs deprecation warnings ([dd4f546](https://github.com/dewet22/givenergy-modbus/commit/dd4f54612d9e0af91310b47ada4ca04cc90510eb), @dewet22)
- add security fix tests and tidy changelog ([2a22379](https://github.com/dewet22/givenergy-modbus/commit/2a22379519840747af7c3902bcdd2c97137af56a), @dewet22)

### 🗑️ Removed

- `pymodbus` runtime dependency — the Modbus protocol is now implemented entirely in-library.
- Old synchronous CLI (spun out to a separate package).

### 🔒 Security

- fix five issues identified in audit ([2e38d5e](https://github.com/dewet22/givenergy-modbus/commit/2e38d5e010a61216faed357a73b088fe4f323137), @dewet22)

## [0.10.1] - 2022-03-03

### 🐛 Fixed

- 🛠 Make `Plant` serializable.

## [0.10.0] - 2022-03-02

### ✨ Added

- 💪 Reintroduced the battery energy totals on the `Battery` model. On some firmware versions that is populated instead
  of the values from the inverter. (#7, via @britkat1980)

### 🔄 Changed

- ⚠️ Breaking change: rejigged the `Plant` model to abstract away `RegisterCache`s and remove some of the toil around
  managing state. `README.md` updated with example implementation.

## [0.9.4] - 2022-02-15

### ✨ Added

- 🛠 Enable CodeQL GitHub workflow for automated code quality scans

### 🐛 Fixed

- 🐛 Allow multiple serial number prefixes to map to the same inverter model name (#6, by @zaheerm)

## [0.9.3] - 2022-02-01

### 🐛 Fixed

- 🧽 Update total energy registers (by @britkat1980)
- 🛠 Re-enable builds back to python v3.7 to support e.g. Raspberry Pi current version
- 🧹 Update python and pre-commit deps, including security fix for loguru

## [0.9.2] - 2022-01-24

### 🐛 Fixed

- 🐛 Scaled registers to use division instead of multiplication – prevents rounding errors.
- 📖 Update README.md to match reality better
- 🧽 Update deps
- 🛠 Try to re-enable GH pages

## [0.9.1] - 2022-01-13

### 🐛 Fixed

- 🐛 The `_time` fault registers don't denote a BCD-encoded timestamp, but seems to be a counter of #cycles the fault
  lasted.
- Sometimes a time slot timestamp is returned as `60` minutes. Guard by taking the modulo-60 instead.

## [0.9.0] - 2022-01-13

### ✨ Added

- 💪 Create `RegisterCache` and `RegisterGetter` to contain the custom register data structures in one place. Also
  started a `Plant` model to be a container for all devices in a given system.
- 🛠 Add JSON processing for the RegisterCache – mostly to help with testing but also expecting debugging other plants
  to benefit from it.
- 👷 Add some more test cases with actual register data.
- 🚨 Added some recovery logic to the framer – try to scan ahead for other messages instead of truncating the entire
  buffer when there's unexpected data incoming. Hopefully this helps when the communication stream seems to get out of
  sync a bit.
- 🙅 Add an `ErrorResponse` PDU so we can try and cope better when the inverter throws error responses.
- 🧽 Added `absolufy-imports` and `autoflake` to pre-commit checks.

### 🔄 Changed

- ⚠️ Ensure we check charge and discharge limits: current hardware cannot support >50% (i.e. >2.6kW) rates.
- ✅ Make sure we query the 180+ block of input registers too, since it contains (amongst others) battery energy
  counters.
- 🤔 Split out querying the battery/BMS registers since this will vary depending on how many batteries the user has. The
  slave address of the request determines which battery unit is targeted.
    - Also start modeling the Battery as separate from the Inverter.
- 🔎 Collapse the register cache to a single dict since we can use the `HoldingRegister`/`InputRegister` identity to
  discern between the types. It makes the data structures a lot simpler.
- 🛠 Improve the CLI – it is already a useful tool to dump registers for debugging right now.
- 😳 Changed to target slave id 0x11 by default instead of 0x32. 0x32 shadows 0x11 but seems to be the first battery,
  with subsequent batteries living at the following slave addresses.
    - ☝️ reverted that change because it seems to affect the cloud metrics quite badly when you query frequently.
- 🤫 Squelch flake8 warnings about missing constructor and magic method docstrings.
- 🩹 Update README to show usage properly.
- 🧹 Update python deps.

## [0.8.0] - 2022-01-09

### ✨ Added

- A large number of convenience methods in the client to alter the state of the inverter:
    - `enable_charge_target(target_soc: int)` & `disable_charge_target()`
    - `enable_charge()` & `disable_charge()`
    - `enable_discharge()` and `enable_discharge()`
    - `set_battery_discharge_mode_max_power()` and `set_battery_discharge_mode_demand()`
    - `set_charge_slot_n((start_time: datetime.time, end_time: datetime.time))` and `reset_charge_slot_n()`
      for slots 1 & 2. Also matching `set_discharge_slot_n((start_time, end_time))` and `reset_discharge_slot_n()`.
    - `set_mode_dynamic()` to maximise storage of generation and discharge during demand. This mirrors "mode 1"
      operation in the portal.
    - `set_mode_storage(slot_1, [slot_2], [export])` which keeps the battery charge topped-up and discharges during
      specified periods. This mirrors modes 2-4 in the portal.
    - `set_datetime(datetime)` to set the inverter date & time.
- Ensure we _always_ close the network socket after every request. Sometimes the inverter turns orange/grey in the
  portal after executing queries via this library, and this seems to mitigate against it – possible the inverter TCP
  stack isn't closing half-closed sockets aggressively enough?

### 🔄 Changed

- **Potentially breaking:** Once again, pretty wholesale renaming of registers to more official designations, and
  standardising naming somewhat. Part of the motivation for adding more convenience functions is so clients never have
  to deal with register names directly, so this should hopefully make future renaming easier.

## [0.7.0] - 2022-01-05

### ✨ Added

- Another register whitelist and check in the `WriteHoldingRegisterRequest` PDU as another layer of checks to not
  inadvertently write to unsafe registers. Add a test to ensure the allow list stays in sync with the register
  definitions from `model.register_banks.HoldingRegister`.
- A bunch of convenience methods to write data to the inverter without needing any knowledge of registers.
  See `client.GivEnergyClient` which has a number of `set_*` methods.

### 🔄 Changed

- Split out the end-user client functionality from the Modbus client - they were getting too entangled unnecessarily.
  Updated example code in README for reference.
- Renamed `target_soc` to `battery_target_soc` instead.

## [0.6.2] - 2022-01-04

### 🐛 Fixed

- Will this fix `mindsers/changelog-reader-action@v2`?

## [0.6.1] - 2022-01-04

### 🐛 Fixed

- Fix stupid pypi classifier strictness

## [0.6.0] - 2022-01-04

### 🔄 Changed

- **[BREAKING CHANGE]** registers have been widely renamed for consistency and clarity. The joys of a pre-release API.
- Checked all the registers and their values to make sense. Added units for most that are self-evident. The
  `Inverter` object is shaping up nicely as a user-friendly representation of the inverter dataset – TODO is likely
  splitting out a `Battery` representation too, to account for systems with multiple battery units (and those without
  batteries at all!). The same might make sense for the PV aspect as well.

### 🐛 Fixed

- Avoid loading a whole batch of input registers that seem completely unused and save a network call.
- Match prod release workflow to preview to use py3.9
- Update PyPI classifiers to specify Alpha quality :)

## 0.5.0 (2022-01-04)

- Simplify the client contract so you only work with structured data instead of register banks.
- Add example use to README

## 0.4.0 (2022-01-03)

- Implement writing values to single holding registers

## 0.3.0 (2022-01-03)

- Make register definitions a bit more flexible to cater for units and descriptions in future

## 0.2.0 (2022-01-03)

- Fix GitHub actions & codecov

## 0.1.1 (2022-01-02)

- Update deps
- Rename a few class names for consistency
- Add a few more attributes to export

## 0.1.0 (2022-01-02)

- First release on PyPI
