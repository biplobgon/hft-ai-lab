# Future Improvements & Next Action Items

## Suggested Small Incremental Improvements

### ✅ 1. Fix package naming / packaging consistency
**Status: COMPLETED**

~~setup.py declares package name hft-ai-lab, but Python package names cannot contain -.~~
~~The repo root has __init__.py, but CI/Makefile refer to hft_ai_lab, which does not exist.~~

**Solution Applied:**
- Renamed package directory to `hft_ai_lab/` under repo root
- Updated `setup.py` to use `packages=find_packages(include=["hft_ai_lab", "hft_ai_lab.*"])`
- All module directories (01-08) moved into `hft_ai_lab/`
- Added `.coveragerc` for proper coverage reporting
- Package imports and pytest coverage now work correctly

---

### 2. Align dependencies between requirements.txt and setup.py

**Status: COMPLETED**

~~Issue:~~
~~requirements.txt includes ts-kalman, protobuf, msgpack, python-dotenv, requests but setup.py does not~~
~~setup.py includes websockets and click, but requirements.txt comments them out as optional~~
~~Discrepancy between two dependency sources~~

**Solution Applied:**
- Added missing dependencies to `setup.py` install_requires: ts-kalman, protobuf, msgpack, python-dotenv, requests
- Added `pytest-benchmark>=4.0.0` to `extras_require["dev"]` (was missing but referenced in tests)
- Created `requirements-base.txt` — runtime dependencies only
- Created `requirements-dev.txt` — base + dev/testing tools
- Created `requirements-optional.txt` — data providers (alpaca, polygon, ccxt)
- Updated `requirements.txt` to include all and document the modular structure
- Updated `Makefile` with new install targets: `install-base`, `install-dev`, `install-all`
- Created `DEPENDENCY_ALIGNMENT.md` documenting the structure and mapping

---

### 3. Fix CI / Makefile references to missing directories/files

**Issue:**
- `.github/workflows/ci.yml` runs `pytest tests/integration/`, but `tests/integration/` does not exist
- Benchmark workflow runs `pytest tests/performance/ -v --benchmark-only`, but `tests/performance/` does not exist
- `pytest-benchmark` is not installed yet CI workflow tries to use it
- `Makefile` also references these nonexistent paths

**Recommendation:**
- Option A: Remove stale CI targets (`tests/integration/`, `tests/performance/`, benchmark job)
- Option B: Create missing test directories and populate them
- Update `Makefile` to match existing test structure
- Remove benchmark job from CI unless performance tests are added

---

### 4. Add missing test dependency or remove benchmark-specific code

**Issue:**
- `tests/test_sample.py` uses a `benchmark` fixture
- `requirements.txt` / `setup.py` do not include `pytest-benchmark` as a dev dependency
- Test will fail when executed

**Recommendation:**
- Add `pytest-benchmark>=4.0.0` to `setup.py` extras `dev` section
- Or: Remove the `test_feature_computation_speed()` benchmark test if not needed
- Ensure all dev dependencies are properly declared in `setup.py`

---

### 5. Improve README and metadata placeholders

**Issue:**
- `README.md` and `setup.py` contain placeholder values: `yourusername`, `your.email@example.com`, `Your Name`
- CI badge points to non-existent repo URL
- Quickstart shows only Linux activation (`source venv/bin/activate`), not Windows

**Recommendation:**
- Update all placeholders with actual repository owner/email
- Fix CI badge to point to `biplobgon/hft-ai-lab`
- Add Windows activation path to quickstart:
  ```bash
  # Windows
  .\venv\Scripts\Activate.ps1
  # or
  .\venv\Scripts\activate.bat
  
  # Linux / macOS
  source venv/bin/activate
  ```
- Verify all README code examples are accurate post-packaging fix

---

### 6. Add basic project configuration files

**Issue:**
- No centralized configuration for linting, formatting, type-checking
- Duplication across `CI`, `Makefile`, and local tool configs
- Modern Python projects use `pyproject.toml`

**Recommendation:**
- Create `pyproject.toml` with:
  - `[build-system]` — build backend config
  - `[project]` — metadata (name, version, dependencies)
  - `[tool.black]` — code formatting settings
  - `[tool.isort]` — import sorting settings
  - `[tool.mypy]` — type-checking settings
  - `[tool.pytest.ini_options]` — pytest config
- Create or update `setup.cfg` with `[flake8]` and `[pylint]` sections
- Reduces duplication and improves IDE integration

---

### 7. Cleanup / consistency

**Issue:**
- `.gitignore` includes `data/` and `models/` unconditionally, but these may be needed for CI/testing
- `Makefile` has a `docs` target marked "not yet implemented"
- `CONTRIBUTING.md` / `DEVELOPMENT.md` may reference old package structure

**Recommendation:**
- Review `.gitignore`: consider if `data/` and `models/` should be version-controlled for tests
- Either implement `docs` generation (Sphinx/MkDocs) or remove the target from `Makefile`
- Update `CONTRIBUTING.md` and `DEVELOPMENT.md` to reflect:
  - New `hft_ai_lab/` package structure
  - Correct import statements
  - Updated test/development workflow

---

## Priority Order (Recommended)

| Priority | Item | Effort | Impact |
|----------|------|--------|--------|
| 1 | ✅ Package naming fix | Low | High |
| 2 | ✅ Align dependencies (req.txt vs setup.py) | Low | High |
| 3 | Fix CI/Makefile missing test paths | Low | High |
| 4 | Add pytest-benchmark dependency | Low | Medium |
| 5 | Update README & metadata | Low | Medium |
| 6 | Add pyproject.toml & setup.cfg | Medium | High |
| 7 | Cleanup & consistency updates | Low | Low |

---

## Next Steps

1. **Short-term (this week):**
   - [x] Fix package naming (DONE)
   - [x] Align dependencies between files (DONE)
   - [ ] Remove/fix stale CI test paths
   - [x] Add pytest-benchmark to dev deps (DONE)
   - [ ] Update README with correct metadata & Windows quickstart

2. **Medium-term (next sprint):**
   - [ ] Create `pyproject.toml` with centralized config
   - [ ] Update `CONTRIBUTING.md` and `DEVELOPMENT.md`
   - [ ] Review and clean up `.gitignore`

3. **Long-term:**
   - [ ] Implement documentation generation
   - [ ] Add integration & performance test suites
   - [ ] Continuous CI/CD improvement
