# dstack

[poteto](https://x.com/poteto)(Lauren Tan)의 [pstack](https://github.com/cursor/plugins/tree/main/pstack)을 Doggy-Footprint가 자기 방식으로 고쳐 쓰는 Claude Code 플러그인이다. pstack은 MIT 라이선스이고, 저작권 표시는 [LICENSE](./LICENSE)에 그대로 있다.

## 일하는 방식

skill을 고칠 때는 [일하는 방식 rubric](https://gist.github.com/Doggy-Footprint/15f1a06c13960cd0a046ff838134bb99)에 맞춘다. agent가 무엇을 묻고 무엇을 스스로 정하는지, 어디까지 확인하고 언제 멈추는지를 상황별로 적은 채점 기준이다.

## 설치

```bash
claude plugin marketplace add Doggy-Footprint/claude-plugins
claude plugin install dstack@doggy-footprint
```

## 업데이트

```bash
claude plugin marketplace update doggy-footprint
claude plugin update dstack@doggy-footprint
```

업데이트는 Claude Code를 재시작해야 적용된다. 세션 안에서는 `/plugin` 메뉴로도 할 수 있다. 새 버전을 받으려면 dstack 커밋이 push돼 있어야 하고, 마켓플레이스 저장소(`Doggy-Footprint/claude-plugins`)도 그 커밋을 가리키고 있어야 한다.
