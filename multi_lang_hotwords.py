import json
from typing import Dict, Union, Optional


class MultiLangHotwords:
    """
    多语言客户端热词配置统一适配层
    
    支持将热词组 JSON 转换为 Java、C#、C++ 等语言的热词配置代码片段。
    
    输入格式示例：
        {
            "阿里巴巴": 30,
            "达摩院": 40,
            "FunASR": 50
        }
    """
    
    def __init__(self, hotwords: Optional[Union[Dict[str, int], str]] = None):
        """
        初始化 MultiLangHotwords 类
        
        Args:
            hotwords: 热词组，可以是字典或 JSON 字符串
                - 字典格式: {"热词1": 权重1, "热词2": 权重2, ...}
                - JSON 字符串格式: '{"热词1": 权重1, "热词2": 权重2, ...}'
        """
        self._hotwords: Dict[str, int] = {}
        
        if hotwords is not None:
            if isinstance(hotwords, str):
                self._hotwords = json.loads(hotwords)
            elif isinstance(hotwords, dict):
                self._hotwords = hotwords.copy()
            else:
                raise TypeError("hotwords 必须是字典或 JSON 字符串")
    
    def add_hotword(self, word: str, weight: int = 10) -> None:
        """
        添加单个热词
        
        Args:
            word: 热词文本
            weight: 热词权重，默认为 10
        """
        self._hotwords[word] = weight
    
    def remove_hotword(self, word: str) -> bool:
        """
        移除单个热词
        
        Args:
            word: 要移除的热词文本
            
        Returns:
            是否成功移除
        """
        if word in self._hotwords:
            del self._hotwords[word]
            return True
        return False
    
    def get_hotwords(self) -> Dict[str, int]:
        """
        获取当前热词字典
        
        Returns:
            热词字典的副本
        """
        return self._hotwords.copy()
    
    def to_java(self, variable_name: str = "hotwords") -> str:
        """
        生成 Java 热词配置代码片段
        
        Java 客户端热词格式分析 (参考 FunasrWsClient.java):
        - 输入格式: "热词1 权重1 热词2 权重2 ..." (空格分隔)
        - 例如: "阿里巴巴 30 达摩院 40"
        - 代码中会解析为 JSONObject，然后转为 JSON 字符串
        
        Args:
            variable_name: 变量名
            
        Returns:
            可直接复制到 Java main 函数中的代码片段
        """
        if not self._hotwords:
            return f'String {variable_name} = "";'
        
        parts = []
        for word, weight in self._hotwords.items():
            parts.append(f'"{word}"')
            parts.append(f'"{weight}"')
        
        joined = ' + " " + '.join(parts)
        
        code = f'''// Java 热词配置
// 格式: "热词1 权重1 热词2 权重2 ..."
String {variable_name} = {joined};

// 使用方式 (参考 FunasrWsClient.java):
// 1. 通过命令行参数传递:
//    parser.addArgument("--hotwords")
//        .help("hotwords, splited by space, hello 30 nihao 40")
//        .setDefault("")
//        .type(String.class)
//        .required(false);
//
// 2. 在 sendJson 方法中会被解析为 JSONObject:
//    if(FunasrWsClient.hotwords.trim().length()>0)
//    {{
//        String regex = "\\\\d+";
//        JSONObject jsonitems = new JSONObject();
//        String[] items=FunasrWsClient.hotwords.trim().split(" ");
//        Pattern pattern = Pattern.compile(regex);
//        String tmpWords="";
//        for(int i=0;i<items.length;i++)
//        {{
//            Matcher matcher = pattern.matcher(items[i]);
//            if (matcher.matches()) {{
//                jsonitems.put(tmpWords.trim(), items[i].trim());
//                tmpWords="";
//                continue;
//            }}
//            tmpWords=tmpWords+items[i]+" ";
//        }}
//        obj.put("hotwords", jsonitems.toString());
//    }}'''
        
        return code
    
    def to_csharp(self, variable_name: str = "hotword") -> str:
        """
        生成 C# 热词配置代码片段
        
        C# 客户端热词格式分析 (参考 WebScoketClient.cs 和 Program.cs):
        - 从 hotword.txt 文件读取，每行一个热词
        - 读取后用空格连接成一个字符串
        - 传递时直接放入 JSON 字符串中
        
        Args:
            variable_name: 变量名
            
        Returns:
            可直接复制到 C# main 函数中的代码片段
        """
        if not self._hotwords:
            return f'string {variable_name} = "";'
        
        words_list = '", "'.join(self._hotwords.keys())
        
        code = f'''// C# 热词配置
// 方式1: 直接定义字符串变量
string {variable_name} = "{self._to_csharp_format()}";

// 方式2: 从列表构建 (参考 Program.cs 中的 loadhotword 方法)
List<string> hotwordList = new List<string> {{ "{words_list}" }};
string {variable_name}FromList = string.Join(" ", hotwordList);

// 使用方式 (参考 WebScoketClient.cs):
// 1. 在 JSON 中直接使用:
//    string firstbuff = string.Format(
//        "{{\\"mode\\": \\"offline\\", \\"wav_name\\": \\"{{0}}\\", \\"is_speaking\\": true,\\"hotwords\\":\\"{{1}}\\"}}",
//        Path.GetFileName(file_name), WSClient_Offline.hotword);
//    client.Send(firstbuff);
//
// 2. 从文件读取 (参考 Program.cs loadhotword 方法):
//    static void loadhotword()
//    {{
//        string filePath = "hotword.txt";
//        try
//        {{
//            using (StreamReader sr = new StreamReader(filePath))
//            {{
//                string line;
//                while ((line = sr.ReadLine()) != null)
//                {{
//                    hotword += line;
//                    hotword += " ";
//                }}
//            }}
//        }}
//        catch (Exception ex)
//        {{
//            Console.WriteLine("读取文件时发生错误：" + ex.Message);
//        }}
//        finally
//        {{
//            if (hotword.Length > 0 && hotword[hotword.Length - 1] == ' ')
//                hotword = hotword.Substring(0, hotword.Length - 1);
//        }}
//    }}'''
        
        return code
    
    def to_cpp(self, style: str = "both") -> str:
        """
        生成 C++ 热词配置代码片段
        
        C++ 客户端热词格式分析 (参考 paraformer.cpp 和 funasrruntime.cpp):
        有两种方式:
        1. CompileHotwordEmbedding(std::string &hotwords): 用空格分隔的字符串
           - 格式: "热词1 热词2 热词3 ..." (只有热词，没有权重)
           - 代码中: std::vector<std::string> hotword_array = split(hotwords, ' ');
        
        2. FunWfstDecoderLoadHwsRes: 使用 unordered_map<string, int>
           - 格式: unordered_map<string, int> 键值对
           - 代码中: FunWfstDecoderLoadHwsRes(handle, inc_bias, hws_map);
        
        Args:
            style: 生成样式，可选值:
                - "string": 仅生成字符串格式 (用于 CompileHotwordEmbedding)
                - "map": 仅生成 unordered_map 格式 (用于 FunWfstDecoderLoadHwsRes)
                - "both": 生成两种格式 (默认)
            
        Returns:
            可直接复制到 C++ 代码中的代码片段
        """
        if not self._hotwords:
            if style == "string" or style == "both":
                return 'std::string hotwords = "";'
            else:
                return 'std::unordered_map<std::string, int> hotwords_map;'
        
        code_parts = []
        
        if style == "string" or style == "both":
            words_str = '", "'.join(self._hotwords.keys())
            string_code = f'''// C++ 热词配置 - 字符串格式 (用于 CompileHotwordEmbedding)
// 参考 paraformer.cpp 中的 CompileHotwordEmbedding 方法:
// std::vector<std::vector<float>> Paraformer::CompileHotwordEmbedding(std::string &hotwords)
// {{
//     ...
//     if (!hotwords.empty()) {{
//       std::vector<std::string> hotword_array = split(hotwords, ' ');
//       ...
//     }}
// }}

std::string hotwords_str = "{self._to_cpp_string_format()}";

// 使用示例:
// auto hw_emb = CompileHotwordEmbedding(hotwords_str);'''
            code_parts.append(string_code)
        
        if style == "map" or style == "both":
            map_entries = []
            for word, weight in self._hotwords.items():
                map_entries.append(f'    {{"{word}", {weight}}}')
            map_str = ',\n'.join(map_entries)
            
            map_code = f'''
// C++ 热词配置 - unordered_map 格式 (用于 FunWfstDecoderLoadHwsRes)
// 参考 funasrruntime.cpp 中的 FunWfstDecoderLoadHwsRes 方法:
// _FUNASRAPI void FunWfstDecoderLoadHwsRes(
//     FUNASR_DEC_HANDLE handle, int inc_bias, unordered_map<string, int> &hws_map)
// {{
//     funasr::WfstDecoder* wfst_decoder = (funasr::WfstDecoder*)handle;
//     if (!wfst_decoder)
//         return;
//     wfst_decoder->LoadHwsRes(inc_bias, hws_map);
// }}

std::unordered_map<std::string, int> hotwords_map = {{
{map_str}
}};

// 使用示例:
// int inc_bias = 10; // 增量偏置值
// FunWfstDecoderLoadHwsRes(dec_handle, inc_bias, hotwords_map);'''
            code_parts.append(map_code)
        
        return '\n'.join(code_parts)
    
    def to_json(self) -> str:
        """
        生成 JSON 格式的热词配置
        
        Returns:
            JSON 字符串
        """
        return json.dumps(self._hotwords, ensure_ascii=False, indent=2)
    
    def _to_csharp_format(self) -> str:
        """
        转换为 C# 格式的热词字符串
        C# 格式: "热词1 热词2 热词3 ..." (只有热词，空格分隔)
        """
        return ' '.join(self._hotwords.keys())
    
    def _to_cpp_string_format(self) -> str:
        """
        转换为 C++ 字符串格式
        C++ 格式: "热词1 热词2 热词3 ..." (只有热词，空格分隔)
        """
        return ' '.join(self._hotwords.keys())
    
    def __str__(self) -> str:
        return self.to_json()
    
    def __repr__(self) -> str:
        return f"MultiLangHotwords({self._hotwords})"
