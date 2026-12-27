# 무드애드 독립 서비스 페이지 관리

- 서비스 목록: services/index.html
- 페이지별 사진: services/assets/ 디렉터리의 이미지 파일
- 서비스 페이지는 각각 독립된 HTML입니다. 웹페이지의 제목·설명·본문 및 사진 교체 영역을 따로 변경할 수 있습니다.
- 공통 디자인: services/assets/service.css
- 공통 스크롤 애니메이션: services/assets/service.js

## 사진 교체
각 HTML의 `data-photo-slot="페이지명"` 표시 영역을 찾습니다.
이미지가 없는 페이지는 다음과 같이 빈 `figure` 안에 실제 이미지 태그를 추가하세요.

```html
<figure class="photo-frame" data-photo-slot="brand-blog">
  <img src="/services/assets/원하는사진.webp"
       alt="사진의 실제 내용에 맞는 설명"
       width="1400" height="680" loading="lazy" decoding="async">
</figure>
```

사진이 표시될 때는 figure의 aria-hidden 속성을 제거하세요.
가로 사진을 권장합니다. 이미지 크기에 따라 가로·세로 속성은 실제 파일과 일치시키세요.
사진은 각 페이지마다 교체할 수 있으며, 크게 자르지 않아야 한다면 해당 페이지의 object-fit을 contain으로 변경합니다.
실제 고객의 사진, 성과 수치, 후기는 공개 동의 및 자료 확인 후에만 추가하세요.
연출 이미지는 실제 사례로 표시하지 않습니다.

## 서비스 디자인 2차 개편 (2026-12-27)
- 서비스별 대표 사진은 `local-editorial.webp`, `daangn-editorial.webp`, `brand-blog-editorial.webp`, `social-editorial.webp`, `review-editorial.webp`입니다. 해당 `figure[data-photo-slot]` 내부의 `img` 경로·alt·가로세로 속성을 바꾸면 됩니다. 연출 이미지 표시도 실제 사진으로 교체할 때 맞게 수정하세요.
- 검색 노출 개선, 검색광고, 웹 제작 페이지는 첫 화면에 실제 기능형 구성 예시를 사용합니다. 아래쪽 `figure.optional-photo[data-photo-slot]`는 비어 있으면 표시되지 않으며 사진을 추가하면 표시됩니다.
- `service.css`와 `service.js`가 공통으로 적용됩니다. 위쪽 메뉴, 서비스 탭, 단계 선택, 질문, 검색 예시, 기기 선택, 서비스 분류가 각각 동작하도록 구성했습니다. 각 HTML의 `data-tab`, `data-panel` 등 연결 ID는 수정 시 함께 유지하세요.
- 제작 예시와 연출 이미지는 실제 고객의 사례나 성과를 나타내지 않습니다.
