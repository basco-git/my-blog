# my-blog

모두의연구소 아이펠에서 배운 것들을 기록하는 블로그

https://basco-git.github.io/my-blog/

## 새 글 html 만들기

Velog용 md를 쓴 뒤, 같은 내용의 html을 만든다. 사용법은 `tools/md2html.py` 맨 위 주석에 있다.

```bash
python tools/md2html.py posts/2026-11-27-talktalk-hackathon.md posts/2026-11-27-talktalk-hackathon.html "제목" "한 줄 설명" 2026-11-27 "2026년 11월 27일" "아이펠,AI에이전트,해커톤,프로젝트 회고"
```

`index.html`의 글 카드는 직접 맨 위에 추가한다.
