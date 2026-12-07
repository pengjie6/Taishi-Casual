namespace Watermelon.BubbleMerge
{
    /// <summary>
    /// 云朵漫享时光 - 关卡名称工具
    /// 按关卡序号轮换 晨风 / 午后 / 晚霞 三个主题系列
    /// 仅提供显示文本, 不参与任何游戏逻辑
    /// </summary>
    public static class CloudLevelName
    {
        private static readonly string[] STAGES = { "晨风", "午后", "晚霞" };

        /// <summary>根据关卡序号(0起)获取主题名</summary>
        public static string StageOf(int levelIndex)
        {
            int i = levelIndex % STAGES.Length;
            if (i < 0) i += STAGES.Length;
            return STAGES[i];
        }

        /// <summary>完整显示名: 云程 N · 主题</summary>
        public static string Format(int levelIndex)
        {
            return "云程 " + (levelIndex + 1) + " · " + StageOf(levelIndex);
        }
    }
}
