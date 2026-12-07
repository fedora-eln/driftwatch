<template>
  <div class="z-40 shrink-0">
    <footer class="bg-cr-navbar py-3">
      <div
        class="mx-auto flex max-w-[1400px] flex-wrap items-start gap-x-8 gap-y-3 px-5"
      >
        <div class="grid min-w-0 flex-1 grid-cols-1 gap-4 sm:grid-cols-3">
          <div>
            <h5 class="mb-1 text-sm font-semibold text-white">Driftwatch</h5>
            <ul class="list-none space-y-0.5">
              <li>
                <a
                  class="text-xs text-cr-muted no-underline hover:text-gray-400 hover:underline"
                  href="https://release-monitoring.org/"
                  >Release Monitoring</a
                >
              </li>
              <li>
                <a
                  class="text-xs text-cr-muted no-underline hover:text-gray-400 hover:underline"
                  href="https://koji.fedoraproject.org/koji/"
                  >Fedora Koji</a
                >
              </li>
            </ul>
          </div>

          <div>
            <h5 class="mb-1 text-sm font-semibold text-white">Fedora ELN</h5>
            <ul class="list-none space-y-0.5">
              <li>
                <a
                  class="text-xs text-cr-muted no-underline hover:text-gray-400 hover:underline"
                  href="https://docs.fedoraproject.org/en-US/eln/"
                  >Fedora ELN Docs</a
                >
              </li>
              <li>
                <a
                  class="text-xs text-cr-muted no-underline hover:text-gray-400 hover:underline"
                  href="https://tiny.distro.builders/"
                  >Content Resolver</a
                >
              </li>
              <li>
                <a
                  class="text-xs text-cr-muted no-underline hover:text-gray-400 hover:underline"
                  href="https://github.com/fedora-eln/eln/issues"
                  >Issue Tracker</a
                >
              </li>
            </ul>
          </div>

          <div>
            <h5 class="mb-1 text-sm font-semibold text-white">
              Fedora Project
            </h5>
            <ul class="list-none space-y-0.5">
              <li>
                <a
                  class="text-xs text-cr-muted no-underline hover:text-gray-400 hover:underline"
                  href="https://docs.fedoraproject.org/en-US/project/"
                  >About Fedora</a
                >
              </li>
              <li>
                <a
                  class="text-xs text-cr-muted no-underline hover:text-gray-400 hover:underline"
                  href="https://fedoraproject.org/"
                  >Get Fedora</a
                >
              </li>
            </ul>
          </div>
        </div>

        <div class="max-w-xs text-xs leading-snug text-cr-muted">
          <img
            class="mb-1 block h-6 w-auto"
            src="/images/redhat.png"
            alt="Red Hat"
            width="168"
            height="40"
          />
          <p>
            Fedora is sponsored by Red Hat.
            <a
              class="text-cr-muted hover:text-gray-400"
              href="https://www.redhat.com/en/technologies/linux-platforms/articles/relationship-between-fedora-and-rhel"
              >Learn more »</a
            >
          </p>
        </div>
      </div>
    </footer>
  </div>
</template>
