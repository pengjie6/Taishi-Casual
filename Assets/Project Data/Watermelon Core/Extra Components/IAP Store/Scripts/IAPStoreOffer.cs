using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

#if MODULE_IAP
using UnityEngine.Purchasing;
#endif

namespace Watermelon.IAPStore
{
    public abstract class IAPStoreOffer : MonoBehaviour, IIAPStoreOffer
    {
        [SerializeField] ProductKeyType productKey;

        [Space]
        [SerializeField] IAPButton purchaseButton;

        public GameObject GameObject => gameObject;

        private RectTransform rect;
        public float Height => rect.sizeDelta.y;

        private SimpleBoolSave save;
        protected bool Bought => !save.Value;

        private ProductData product;

        protected virtual void Awake()
        {
            rect = GetComponent<RectTransform>();
        }

        public void Init()
        {
            save = SaveController.GetSaveObject<SimpleBoolSave>($"Product_{productKey}");

            product = IAPManager.GetProductData(productKey);

            // 用金币购买的礼盒没有 IAPButton，这里全部做空引用保护
            bool isNonConsumable = product != null && product.ProductType == ProductType.NonConsumable;
            bool isPurchased = (product != null && product.IsPurchased) || (isNonConsumable && save.Value);

            if (isPurchased)
            {
                ReapplyOffer();

                if (isNonConsumable)
                    Disable();
                else if (purchaseButton != null)
                    purchaseButton.Init(productKey);
            }
            else
            {
                if (purchaseButton != null)
                    purchaseButton.Init(productKey);

                IAPManager.OnPurchaseComplete += OnPurchaseComplete;
            }
        }

        /// <summary>
        /// 金币购买成功后发放礼盒内容。一次性礼盒会同时标记已购买并隐藏。
        /// </summary>
        public void ApplyCoinPurchase()
        {
            if (save == null)
                save = SaveController.GetSaveObject<SimpleBoolSave>($"Product_{productKey}");

            if (product != null && product.ProductType == ProductType.NonConsumable && save.Value)
                return;

            ApplyOffer();

            save.Value = true;

            if (product != null && product.ProductType == ProductType.NonConsumable)
                Disable();
        }

        public void Disable()
        {
            IAPManager.OnPurchaseComplete -= OnPurchaseComplete;

            gameObject.SetActive(false);
        }

        private void OnPurchaseComplete(ProductKeyType key)
        {
            if (productKey == key)
            {
                ApplyOffer();

                if (product.ProductType == ProductType.NonConsumable) Disable();

                save.Value = true;
            }
        }

        protected abstract void ApplyOffer();
        protected abstract void ReapplyOffer();
    }
}