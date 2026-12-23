import re

def check_impl(main):
    return bool(re.search(r'\b(?:class|interface|enum|record)\s+\w+[^\{]*\{', main))

def check_test(main):
    has_class = bool(re.search(r'\bclass\s+\w+[^\{]*\{', main))
    has_test_method = bool(re.search(r'@Test\s+(?:@[A-Za-z0-9_]+(?:\([^)]*\))?\s+)*(?:[\w<>\[\]]+\s+)+\w+\s*\([^)]*\)[^\{]*\{', main))
    return has_class and has_test_method

cases_impl = [
    ("public class Foo {", True),
    ("interface Bar extends Foo {", True),
    ("please provide the class diagram", False),
    ("public record Baz(int x) {", True),
]

for c, expected in cases_impl:
    assert check_impl(c) == expected, f"Impl failed: {c}"

cases_test = [
    ("class MyTest {\n@Test\nvoid myTest() {\n}\n}", True),
    ("class MyTest {\n@Test\n@DisplayName(\"abc\")\npublic void myTest() {\n}\n}", True),
    ("class MyTest {\n@Test\npublic final void myTest() {\n}\n}", True),
    ("class MyTest {\n@Test\npublic List<String> myTest() {\n}\n}", True),
    ("Here is a @Test method that you can use.", False),
    ("class MyTest {\n// here is a @Test method\n}", False),
    ("class MyTest { @Test void name() throws Exception { } }", True),
]

for c, expected in cases_test:
    assert check_test(c) == expected, f"Test failed: {c}"

print("All tests passed.")
