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
