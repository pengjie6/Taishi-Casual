using System;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 激励广告弹窗
/// </summary>
public class AdConfirm : MonoBehaviour
{
    private static AdConfirm instance;

    [SerializeField] private Button btnClose;
    [SerializeField] private Button btnConfirm;
    private Action onCompleted;

    public static void Show(Action callBack)
    {
        if (instance == null)
        {
            // 加载 AdConfirm 预制体
            GameObject prefab = Resources.Load<GameObject>("AdConfirm");
            if (prefab == null)
            {
                Debug.LogError("AdConfirm 预制体未找到，请确保其位于 Resources 文件夹中。");
                return;
            }

            // 实例化 AdConfirm
            GameObject adConfirmInstance = Instantiate(prefab);
            instance = adConfirmInstance.GetComponent<AdConfirm>();

            if (instance == null)
            {
                Debug.LogError("AdConfirm 脚本未附加到预制体上，请检查预制体设置。");
                Destroy(adConfirmInstance);
                return;
            }
        }

        // 设置回调并显示弹窗
        instance.onCompleted = callBack;
        instance.gameObject.SetActive(true);
    }

    private void Awake()
    {
        if (instance != null && instance != this)
        {
            Destroy(gameObject);
            return;
        }

        instance = this;
        //gameObject.SetActive(false);
        btnClose?.onClick.AddListener(this.OnClose);
        btnConfirm?.onClick.AddListener(this.OnConfirm);
    }

    /// <summary>
    /// 给场景里已经存在的弹窗绑定领奖回调（按钮是直接 SetActive 弹窗的，不会走 Show()）。
    /// </summary>
    public void SetCallback(Action onReward)
    {
        onCompleted = onReward;
    }


    private void OnClose()
    {
        ClosePanel();
    }

    void OnConfirm()
    {
#if UNITY_EDITOR
        ExecuteCallback();
        ClosePanel();
#else
        if (AdManager.Instance == null)
        {
            Debug.LogError("[广告] 场景里没有 AdManager，无法播放广告");
            OnAdError("广告服务未初始化");
            return;
        }
        AdManager.Instance.ShowRewardedVideoAd(OnAdWatched, OnAdError);
#endif
    }

    private void OnAdWatched()
    {
        Debug.Log("广告观看完成");
        ExecuteCallback();
        ClosePanel();
    }

    /// <summary>
    /// 执行领奖回调。回调里抛异常也必须让弹窗正常关闭，
    /// 否则整块面板会一直盖在游戏上，局内就点不动、也没法继续玩了。
    /// </summary>
    private void ExecuteCallback()
    {
        Action callback = onCompleted;
        onCompleted = null;

        if (callback == null)
            return;

        try
        {
            callback.Invoke();
        }
        catch (Exception exception)
        {
            Debug.LogError("[广告] 领奖回调异常：" + exception);
        }
    }

    private void ClosePanel()
    {
        onCompleted = null;

        // 抖音广告期间会把 Time.timeScale 置 0，广告如果异常退出没恢复，游戏会一直「冻住」
        if (Time.timeScale <= 0f)
            Time.timeScale = 1f;

        gameObject.SetActive(false);
    }

    private void OnAdError(string errorMessage)
    {
        Debug.LogError($"广告播放失败: {errorMessage}");
        // 加载 AdError 预制体
        GameObject adErrorPrefab = Resources.Load<GameObject>("AdError");
        if (adErrorPrefab != null)
        {
            // 实例化 AdError
            GameObject adErrorInstance = Instantiate(adErrorPrefab, transform.position, Quaternion.identity);
            // 1 秒后销毁实例
            Destroy(adErrorInstance, 1.5f);
        }
        else
        {
            Debug.LogError("AdError 预制体未找到，请确保其位于 Resources 文件夹中。");
        }
    }
}
