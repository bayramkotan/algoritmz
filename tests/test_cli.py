from algoritmz.cli import main


def test_cli(capsys):
    assert main(["-v"]) == 0
    assert "algoritmz" in capsys.readouterr().out
    assert main(["topics", "--lang", "en"]) == 0
    assert "Bubble sort" in capsys.readouterr().out
    assert main(["run", "bubble", "--array", "3,1,2", "--lang", "tr"]) == 0
    assert "Sıralandı" in capsys.readouterr().out
    assert main(["run", "bubble", "--array", "x", "--lang", "en"]) == 2
    assert main(["explain", "pivot", "--level", "math", "--lang", "en"]) == 0
    assert main(["explain", "nothing"]) == 2
