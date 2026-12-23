# 《汴水听澜》用字

- 正文、名签、行囊与过场对白用[霞鹜文楷](https://github.com/lxgw/LxgwWenKai)。题签用[马善政楷书](https://github.com/googlefonts/mashanzheng)，行书地名用[志莽行书](https://github.com/googlefonts/zhimangxing)。区域名另施飞白效果。界面里题签字库缺字时沿用文楷。
- 建筑上的字和桌上的书不是界面文字。制作匾额、屏风、木刻和账簿时，[雕字工具](../Tools/carved_type.py)逐字查字库。有些文字在稀疏字库里会生成一个闭合的方框，单看三角面数量无法察觉。比如屏背「絜矩之道」和功德簿上「束脩」中的「絜」「脩」，都用文楷补齐。
- 制作机运行 `./Local/py/Scripts/python.exe Tools/ink_check.py`，用 fontTools 核对字形范围、题记、对白、异闻、行囊、问札与许可文件。结果位于 `QA/Scroll/Type.json`。
- 片头英文副题使用 Brian J. Bonislawsky（Astigmatic）设计的 [Marcellus Regular](https://github.com/google/fonts/tree/main/ofl/marcellus)。字体原件和许可均在 [Content/River/Type](../Content/River/Type/)。原件来源见[制作记录](REFERENCES.md)。

| Source | SHA-256 |
| --- | --- |
| [Marcellus-Regular.ttf](https://raw.githubusercontent.com/google/fonts/main/ofl/marcellus/Marcellus-Regular.ttf) | 1cf0cd10b17d35e852729962cc1ffaffed94514895972458345e2df34abb2f81 |
| [OFL.txt](https://raw.githubusercontent.com/google/fonts/main/ofl/marcellus/OFL.txt) | 715ba72697e14daa9b29a333545f69bde7c497b9f77d0a2a4c4a5a752d961801 |
| [METADATA.pb](https://raw.githubusercontent.com/google/fonts/main/ofl/marcellus/METADATA.pb) | 92d2921c8884188edc17ffc3cc7b24ecfb4d237f0d8900f70f3b334e28cdaa45 |
