# Contributing Guide

> Universal AI Platform 기여 가이드

---

## 🤝 기여 방법

### 1. 이슈 리포트
- **버그 리포트**: [Bug Report Template](.github/ISSUE_TEMPLATE/bug_report.md) 사용
- **기능 요청**: [Feature Request Template](.github/ISSUE_TEMPLATE/feature_request.md) 사용
- **설정 도움**: [Config Help Template](.github/ISSUE_TEMPLATE/config_help.md) 사용

### 2. 개발 환경 설정

```bash
# 1. Fork & Clone
git clone https://github.com/your-org/universal-ai-platform.git
cd universal-ai-platform

# 2. 개발 브랜치 생성
git checkout -b feature/your-feature-name

# 3. 개발 의존성 설치
pip3 install -e ".[dev]"
# 또는
pip3 install -r requirements-dev.txt

# 4. Pre-commit 훅 설치
pre-commit install
```

### 3. 코드 스타일

```bash
# 포맷팅
black scripts/ lib/ templates/
isort scripts/ lib/

# 타입 체크
mypy scripts/ lib/

# 린트
ruff scripts/ lib/

# 테스트
pytest tests/ -v
```

---

## 📝 커밋 메시지 규칙

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Type**:
- `feat`: 새로운 기능
- `fix`: 버그 수정
- `docs`: 문서 수정
- `style`: 코드 포맷팅 (기능 변화 없음)
- `refactor`: 리팩토링
- `test`: 테스트 추가/수정
- `chore`: 빌드/설정/도구 변경

**예시**:
```
feat(bootstrap): add support for custom project templates

- Add --template flag to bootstrap.py
- Support custom Jinja2 template directories
- Update documentation

Closes #123
```

---

## 🧪 테스트 작성 가이드

### 단위 테스트
```python
# tests/test_paperclip.py
import pytest
from unittest.mock import Mock, patch
from lib.paperclip_client import PaperclipClient

class TestPaperclipClient:
    @pytest.fixture
    def client(self):
        return PaperclipClient(base_url="http://localhost:3001/api")

    def test_health_check(self, client):
        with patch('requests.get') as mock_get:
            mock_get.return_value.json.return_value = {"status": "ok"}
            mock_get.return_value.status_code = 200
            
            result = client.health_check()
            assert result["status"] == "ok"

    def test_create_company(self, client):
        with patch('requests.post') as mock_post:
            mock_post.return_value.json.return_value = {
                "id": "test-id",
                "name": "Test Company"
            }
            mock_post.return_value.status_code = 201
            
            company = client.create_company("Test Company")
            assert company.name == "Test Company"
```

### 통합 테스트
```python
# tests/test_integration.py
import pytest
from scripts.bootstrap import UniversalBootstrap

class TestBootstrap:
    def test_bootstrap_creates_project_structure(self, tmp_path):
        # Given
        args = argparse.Namespace(
            project="TestProject",
            path=str(tmp_path / "TestProject"),
            desc="Test project",
            budget=10000
        )
        
        # When
        bootstrap = UniversalBootstrap(args)
        bootstrap.bootstrap()
        
        # Then
        assert (tmp_path / "TestProject" / ".hermes" / "config.yaml").exists()
        assert (tmp_path / "TestProject" / ".speckit" / "llm_providers.yaml").exists()
```

---

## 📋 Pull Request 프로세스

### PR 템플릿
```markdown
## 변경 사항
- [ ] 새로운 기능 추가
- [ ] 버그 수정
- [ ] 문서 업데이트
- [ ] 리팩토링

## 변경 내용 설명
<!-- 어떤 변경을 했는지 상세히 설명 -->

## 테스트
- [ ] 단위 테스트 통과
- [ ] 통합 테스트 통과
- [ ] 수동 테스트 완료

## 체크리스트
- [ ] 코드 스타일 가이드 준수 (black, isort, mypy, ruff)
- [ ] 테스트 추가/수정
- [ ] 문서 업데이트 (README, CONFIG.md 등)
- [ ] CHANGELOG.md 업데이트 (해당 시)
- [ ] Breaking change 여부 확인

## 관련 이슈
Closes #ISSUE_NUMBER
```

### 리뷰 기준
1. **기능성**: 요구사항을 충족하는가?
2. **코드 품질**: 가독성, 유지보수성, 성능
3. **테스트**: 충분한 테스트 커버리지
4. **문서**: 관련 문서 업데이트됨
5. **보안**: 시크릿 노출 없음, 권한 최소화

---

## 🔒 보안 가이드라인

### 시크릿 관리
- **절대** 시크릿을 코드에 하드코딩하지 마세요
- `.env.template`만 커밋하고 `.env`는 `.gitignore`에 포함
- 시크릿이 실수로 커밋된 경우: `git filter-branch` 또는 `BFG Repo-Cleaner`로 이력에서 제거

### 의존성 보안
```bash
# 정기적 취약점 스캔
pip-audit
npm audit

# 의존성 업데이트
pip install --upgrade pip
pip list --outdated
npm outdated
```

---

## 📚 문서화 가이드

### 문서 업데이트 원칙
1. **코드와 동기화**: 코드 변경 시 관련 문서 동시 업데이트
2. **예제 포함**: 설정/사용법에는 반드시 실행 가능한 예제 포함
3. **버전 관리**: 주요 변경 시 버전 표기

### 문서 스타일
- **한국어 기본**: 한국어 사용자 대상
- **명령어 블록**: ```bash ``` 사용
- **코드 블록**: 언어 명시 ```python ``` ```yaml ``` ```json ```
- **링크**: 상대 경로 사용 (레포 내부), 절대 경로 (외부)

---

## 🏷️ 버전 관리

### Semantic Versioning
```
MAJOR.MINOR.PATCH
```
- **MAJOR**: Breaking change
- **MINOR**: 새로운 기능 (하위 호환)
- **PATCH**: 버그 수정 (하위 호환)

### 릴리즈 프로세스
```bash
# 1. 버전 업데이트
# pyproject.toml / package.json 버전 변경

# 2. CHANGELOG.md 업데이트
# ## [1.2.0] - 2024-01-15
# ### Added
# - 새로운 기능
# ### Fixed
# - 버그 수정

# 3. 태그 생성
git tag -a v1.2.0 -m "Release v1.2.0"
git push origin v1.2.0

# 4. GitHub Release 생성
# GitHub UI에서 Release 생성 + 아티팩트 업로드
```

---

## 🎯 기여 아이디어 (Good First Issues)

초보 기여자 추천 작업:
- [ ] 문서 오타/번역 수정
- [ ] 테스트 커버리지 확대
- [ ] 설정 예시 추가
- [ ] 새로운 OS 설치 가이드 추가
- [ ] 템플릿 변수 문서화
- [ ] 에러 메시지 개선

---

## 📞 연락처

- **GitHub Issues**: 버그 리포트, 기능 요청
- **GitHub Discussions**: 질문, 아이디어 공유
- **Email**: krill0188@gmail.com (보안 이슈)

---

## 📜 행동 강령

이 프로젝트는 [Contributor Covenant](https://www.contributor-covenant.org/) 행동 강령을 따릅니다. 모든 기여자는 존중받는 환경을 만들기 위해 노력해야 합니다.

---

**감사합니다!** 여러분의 기여가 이 플랫폼을 더 나은 곳으로 만듭니다. 🚀